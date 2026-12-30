"""OSM kısıtlarının, trafik tablolarının ve su yakınlığının kontrolü."""
import csv
from itertools import groupby,pairwise
import networkx as nx
from shapely import Point,LineString,union_all
from model import prepare
from acquire import ROOT,cfg

def network_check(data,base,zones):
    """Aynı uçlarda sadece izin verilen yol sınıflarını genişlet."""
    layers,expanded=prepare(data,include_tertiary=True)
    for code,start in cfg['origins'].items():
        area=next(r['geometry'] for r in layers['sanayi'] if r['osm_id']==cfg['sites'][code])
        for name,graph in [('Ana ağ',base),('Tüm üçüncül yollar dahil',expanded)]:
            path=nx.dijkstra_path(graph,start,cfg['destination'],weight='m')
            line=LineString([graph.nodes[n]['xy'] for n in path])
            edges=[graph[u][v] for u,v in pairwise(path)]
            yield dict(senaryo=code,ag=name,uzunluk_m=line.length,
                       konut100_m=line.intersection(zones['konut100']).length,
                       hassas100_m=line.intersection(zones['hassas100']).length,
                       su100_m=line.intersection(zones['su100']).length,
                       tesis_icinde_m=line.intersection(area).length,
                       hgv_belirsiz_m=sum(d['m'] for d in edges if d['hgv']=='bilinmiyor'),
                       osm_yol_sirasi=' '.join(str(w) for w,_ in groupby(d['osm_id'] for d in edges)))

def counts(layers):
    roads={x['osm_id']:x for x in layers['yollar']}
    with (ROOT/'data/kgm.csv').open(encoding='utf-8-sig') as file:
        for record in csv.DictReader(file):
            r={k:(int(v) if v.isdigit() else v) for k,v in record.items()}
            assert r['toplam']==sum(r[k] for k in ['otomobil','orta_ticari','otobus','kamyon','cekici_romork'])
            road=roads[r['ankraj_osm']]
            assert road['ref']=={'755-03':'D755','030-01':'D030','78-04':'78-04'}[r['kod']]
            pdf=('23IlYollari' if r['kod']=='78-04' else str(r['yil'])[2:])+'TrafikUlasimBilgileri.pdf'
            r['url']='https://www.kgm.gov.tr/SiteCollectionDocuments/KGMdocuments/Istatistikler/TrafikveUlasimBilgileri/'+pdf+'#page='+str(r['sayfa'])
            yield dict(**r,konum='Temsili yol etiketi',geometry=road['geometry'].interpolate(.5,normalized=True))

def audit(G,links,tags,date):
    strict=nx.subgraph_view(G,filter_edge=lambda u,v:tags[G[u][v]['osm_id']].get('hgv') in ('yes','designated'))
    for rid,rows in groupby(links,key=lambda x:x['rota']):
        found=nx.has_path(strict,cfg['origins'][rid[0]],cfg['destination'])
        for wid,segment in groupby(rows,key=lambda x:x['osm_id']):
            t=tags[wid]
            yield dict(rota=rid,osm_id=wid,metre=sum(x['metre'] for x in segment),
                ref=t.get('ref',''),yon=t.get('oneway','etiket yok'),**{k:t.get(k,'bilinmiyor') for k in
                ('access','motor_vehicle','hgv','maxweight','maxheight','maxwidth')},
                acik_hgv_ile_od=found,tarih=date,url='https://www.openstreetmap.org/way/'+str(wid))

def water(layers,zones,links,tags):
    for r in layers['rotalar']:
        line=r['geometry']
        parts=[]
        pos=0
        for e in links:
            if e['rota']!=r['rota']:continue
            t=tags[e['osm_id']]
            for key,label in [('bridge','Köprü'),('tunnel','Tünel')]:
                if t.get(key,'no')!='no':parts.append((pos,pos+e['metre'],label))
            pos+=e['metre']
        cut=line.intersection(zones['su100'])
        for part in getattr(cut,'geoms',[cut]):
            if not part.length:continue
            names={w['ad'] or 'Adsız kol' for w in layers['su'] if w['geometry'].distance(part)<=100.001}
            start,end=sorted(line.project(Point(p)) for p in [part.coords[0],part.coords[-1]])
            flags={label for a,b,label in parts if a<end and b>start}
            yield dict(rota=r['rota'],baslangic_m=start,bitis_m=end,metre=part.length,
                       yol_yapisi=' / '.join(sorted(flags)) or 'Etiket yok',
                       akarsu=' / '.join(sorted(names)),geometry=part)

def housing(layers):
    for code in cfg['origins']:
        pair=[r for r in layers['rotalar'] if r['senaryo']==code]
        a,b=[r['geometry'] for r in pair]
        common=a.intersection(b)
        for row in pair:
            line=row['geometry'].difference(common)
            areas=[x['geometry'] for x in layers['konut'] if line.distance(x['geometry'])<=200]
            yield dict(rota=row['rota'],ayri_kol_m=line.length,konut_poligonu_200m=len(areas),
                       konut_alani_200m_m2=union_all(areas).intersection(line.buffer(200)).area)
