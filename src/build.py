"""Önbellekten çalıştırmak için proje kökünde python src/build.py."""
import csv,json
import geopandas as gpd
from shapely import get_parts, line_merge
from acquire import read, ROOT,cfg
from model import prepare,solve,back
from maps import render

OUT=ROOT/'sonuclar'

def table(name,rows):
    with (OUT/(name+'.csv')).open('w',newline='',encoding='utf-8-sig') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]))
        writer.writeheader()
        for r in rows:
            writer.writerow({k:round(v,6) if isinstance(v,float) else v for k,v in r.items()})

def svgpath(geom):
    def pair(p):
        return [round(p[0]-468000,1),round(4566000-p[1],1)]
    if geom.geom_type=='Point': return pair(geom.coords[0])
    if geom.geom_type.startswith('Multi') or geom.geom_type=='GeometryCollection':
        return ''.join(svgpath(g) for g in geom.geoms if g.geom_type!='Point')
    if geom.geom_type=='Polygon':
        return ''.join(svgpath(r)+'Z' for r in [geom.exterior,*geom.interiors])
    return 'M'+' '.join('%g,%g'%tuple(pair(c)) for c in geom.coords)

def webdata(L,rows,zones,date):
    web={'date':date,'rows':rows,'routes':{},'points':{},'paths':{},'pins':[]}
    for k in ('orman','konut','sanayi','ray','su','yollar','hassas_alan'):
        for r in L[k]:
            name='ana' if k=='yollar' and r['aday'] else k
            web['paths'].setdefault(name,[]).append(svgpath(r['geometry'].simplify(3)))
    for k,z in zones.items():
        web['paths'][k]=[svgpath(z.simplify(1.5))]
    for r in L['uclar']:web['points'][r['kod']]=svgpath(r['geometry'])
    for r in L['rotalar']:web['routes'][r['rota']]=svgpath(r['geometry'])
    for code in cfg['origins']:
        a,b=[r['geometry'] for r in L['rotalar'] if r['senaryo']==code]
        web['routes'][code]=svgpath(line_merge(a.intersection(b)))
    for r in L['hassas_nokta']+L['hassas_alan']:
        web['pins'].append([*svgpath(r['geometry'].representative_point()),r['ad'] or r['tur']])
    (ROOT/'veri.js').write_text('const DATA = '+json.dumps(web,ensure_ascii=False,separators=(',',':'))+';',encoding='utf8')

def main():
    OUT.mkdir(exist_ok=True)
    data=read()
    date=data['osm3s']['timestamp_osm_base'][:10]
    L,G=prepare(data)
    rows,choices,links,zones=solve(L,G)
    table('olcumler',rows)
    table('modeller',choices)
    table('rota_kenarlari',links)
    table('noktalar',[dict(kod=r['kod'],osm_node=r['node_id'],boylam=back(r['geometry'].x,r['geometry'].y)[0],
        enlem=back(r['geometry'].x,r['geometry'].y)[1],sinira_m=r.get('sinira_m')) for r in L['uclar']])
    nearby=[]
    for r in L['rotalar']:
        for f in L['hassas_nokta']+L['hassas_alan']+L['su']:
            d=r['geometry'].distance(f['geometry'])
            if d<=100:
                nearby.append(dict(rota=r['rota'],osm_id=f['osm_id'],tur=f['tur'],ad=f['ad'],en_yakin_m=d))
        for name in ('su100','konut100','hassas100'):
            for g in get_parts(r['geometry'].intersection(zones[name])):
                if g.length>0:
                    L['yakin_kesimler'].append(dict(rota=r['rota'],tur=name,metre=g.length,geometry=g))
    table('yakin_ogeler',nearby)
    L['ag']=[dict(u=u,v=v,**d) for u,v,d in G.edges(data=True)]
    db=OUT/'karabuk.gpkg'
    if db.exists():db.unlink()
    frames={}
    for k,features in L.items():
        df=gpd.GeoDataFrame(features,crs=cfg['crs'])
        assert df.is_valid.all() and not df.is_empty.any(),k
        df.to_file(db,layer=k,driver='GPKG',index=False)
        if k in ('rotalar','alan'):
            df.to_crs(4326).to_file(OUT/(k+'.geojson'),driver='GeoJSON',index=False)
        frames[k]=df
    webdata(L,rows,zones,date)
    render(frames,OUT,date)
    print('Düğüm',len(G),'Yönlü kenar',G.size(),'Rota',len(rows))
    print(frames['rotalar'][['rota','km','konut100_km','hassas100_km','su100_km']])

if __name__=='__main__':
    main()
