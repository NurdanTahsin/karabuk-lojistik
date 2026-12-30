"""Karabük ön etüdü. Tüm iç geometriler UTM metre cinsindendir."""
from collections import defaultdict
from itertools import pairwise
import networkx as nx
from pyproj import Transformer
from shapely import Point, LineString, Polygon, box, union_all, make_valid
from acquire import cfg

project = Transformer.from_crs(4326, cfg['crs'],always_xy=True).transform
back = Transformer.from_crs(cfg['crs'],4326,always_xy=True).transform

def xy(p):
    return project(p['lon'],p['lat'])

def eligible(w,t,classes):
    return (t['highway'].split('_')[0] in classes or w in cfg['feeders']) and all(
        t.get(k) in (None,'yes','designated','permissive') for k in ('hgv','motor_vehicle','vehicle','access'))

def prepare(data, *, include_tertiary=False):
    classes=set(cfg['classes'])
    if include_tertiary:
        classes.add('tertiary')
    items=data['elements']
    layers=defaultdict(list)
    G=nx.DiGraph()
    s,w,n,e=cfg['bbox']
    boundary=Polygon([project(x,y) for x,y in box(w,s,e,n).exterior.coords])
    layers['alan'].append(dict(ad='Sorgu sınırı',geometry=boundary))
    gates={i['id'] for i in items if i['type']=='node' and 'barrier' in i.get('tags',{})}
    for i in items:
        t=i.get('tags',{})
        wid=i['id']
        if i['type']=='relation': continue
        row=dict(osm_id=wid,ad=t.get('name',''))
        if i['type']=='node':
            if 'amenity' in t:
                layers['hassas_nokta'].append(dict(**row,tur=t['amenity'],geometry=Point(xy(i))))
            continue
        coords=list(map(xy,i['geometry']))
        if 'landuse' in t or 'amenity' in t:
            assert i['nodes'][0]==i['nodes'][-1]
            geom=make_valid(Polygon(coords))
            layer='hassas_alan' if 'amenity' in t else dict(industrial='sanayi',residential='konut',forest='orman')[t['landuse']]
            layers[layer].append(dict(**row,tur=t.get('amenity',t.get('landuse')),geometry=geom))
        line=LineString(coords)
        if 'waterway' in t or 'railway' in t:
            layers['su' if 'waterway' in t else 'ray'].append(dict(**row,tur=t.get('waterway','rail'),geometry=line))
        if 'highway' not in t: continue
        ok=eligible(wid,t,classes)
        one=t.get('oneway','yes' if t.get('junction')=='roundabout' else 'no')
        ref=t.get('ref','')
        layers['yollar'].append(dict(**row,sinif=t['highway'],ref=ref,yon=one,aday=int(ok),
                                    hgv=t.get('hgv','bilinmiyor'),yon_etiketi=t.get('oneway','etiket yok'),geometry=line))
        if not ok: continue
        pts=list(zip(i['nodes'],coords))
        if one=='-1': pts.reverse()
        for (u,a),(v,b) in pairwise(pts):
            geom=LineString([a,b])
            if u in gates or v in gates or not boundary.covers(geom) or not geom.length: continue
            G.add_node(u,xy=a)
            G.add_node(v,xy=b)
            for f,g in ([(u,v),(v,u)] if one in ('no','0','false') else [(u,v)]):
                assert not G.has_edge(f,g), 'Çakışık kenarları inceleyin'
                G.add_edge(f,g,osm_id=wid,ref=ref,m=geom.length,
                    hgv=t.get('hgv','bilinmiyor'),low=geom.length if
                    t['highway'].startswith(('secondary','tertiary')) else 0,
                    geometry=LineString([G.nodes[f]['xy'],G.nodes[g]['xy']]))
    # Bu anlık görüntüde dönüş yasakları aday ağ dışındaki yollardan başlıyor.
    active={d['osm_id'] for _,_,d in G.edges(data=True)}
    for i in items:
        if i['type']=='relation' and i['tags'].get('type')=='restriction':
            assert not any(m['ref'] in active for m in i['members'] if m['role']=='from'), 'Dönüş yasağını modelleyin'
    return layers,G

def masks(layers,quad_segs=24):
    for key,radii in cfg['radii'].items():
        group=layers['hassas_nokta']+layers['hassas_alan'] if key=='hassas' else layers[key]
        for r in radii:
            yield key+str(r),union_all([x['geometry'].buffer(r,quad_segs=quad_segs) for x in group])

def solve(layers,G):
    zones=dict(masks(layers))
    for _,_,d in G.edges(data=True):
        for k in ('konut100','hassas100'):
            d[k]=d['geometry'].intersection(zones[k]).length
        for label,(a,b,c) in cfg['profiles'].items():
            d[label]=d['m']+a*d['konut100']+b*d['hassas100']+c*d['low']
    rows,choices,links=[],[],[]
    end=cfg['destination']
    layers['uclar'].append(dict(kod='B',node_id=end,geometry=Point(G.nodes[end]['xy'])))
    H=nx.subgraph_view(G,filter_edge=lambda u,v: cfg['avoid_ref'] not in G[u][v]['ref'].split(';'))
    for code,start in cfg['origins'].items():
        p=Point(G.nodes[start]['xy'])
        site=next(s['geometry'] for s in layers['sanayi'] if s['osm_id']==cfg['sites'][code])
        layers['uclar'].append(dict(kod=code,node_id=start,geometry=p,sinira_m=p.distance(site.boundary)))
        baseline=None
        known=[]
        for label in [*cfg['profiles'],'78-04 hariç']:
            weight=label if label in cfg['profiles'] else 'm'
            path=nx.dijkstra_path(G if weight!='m' else H,start,end,weight=weight)
            edges=list(pairwise(path))
            ds=[G[u][v] for u,v in edges]
            geom=LineString([G.nodes[u]['xy'] for u in path])
            assert abs(geom.length-sum(d['m'] for d in ds))<1e-5
            def overlap(prev):
                return sum(G[u][v]['m'] for u,v in edges if (u,v) in prev[1])/min(prev[2],geom.length)
            match=next((prev for prev in known if overlap(prev)>=cfg['overlap_limit']),None)
            rid=match[0] if match else code+str(len(known))
            choices.append(dict(senaryo=code,model=label,grup=rid,uzunluk_m=geom.length,
                                maliyet=sum(d[weight] for d in ds),
                                ortak_pct=100*overlap(known[0]) if known else 100,
                                grup_ortak_pct=100*overlap(match) if match else 100,
                                birebir=not match or set(edges)==match[1]))
            if match: continue
            r=dict(rota=rid,senaryo=code,km=geom.length/1000,
                   ortak_pct=100*overlap(known[0]) if known else 100,
                   ikincil_km=sum(d['low'] for d in ds)/1000,
                   hgv_belirsiz_km=sum(d['m'] for d in ds if d['hgv']=='bilinmiyor')/1000)
            for k,z in zones.items():
                length=geom.intersection(z).length
                r[k+'_km']=length/1000
                r[k+'_pct']=100*length/geom.length
                if k in ['konut100','hassas100']:
                    assert abs(length-sum(d[k] for d in ds))<1e-4
            if not baseline: baseline=r
            for k in ('km','konut100_km','hassas100_km','su100_km'):
                diff=r[k]-baseline[k]
                r[k+'_fark']=diff
                r[k+'_degisim_pct']=100*diff/baseline[k] if baseline[k] else None
            for label in cfg['profiles']:
                r[label+'_maliyet']=sum(d[label] for d in ds)
            rows.append(r)
            layers['rotalar'].append(dict(**r,geometry=geom))
            for j,((u,v),d) in enumerate(zip(edges,ds)):
                links.append(dict(rota=rid,sira=j+1,u=u,v=v,osm_id=d['osm_id'],ref=d['ref'],metre=d['m']))
            known.append((rid,set(edges),geom.length))
    return rows,choices,links,zones
