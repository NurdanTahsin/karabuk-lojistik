"""Copernicus GLO-30. Yüzey profili kesin yol kotu vermez."""
from pathlib import Path
import math, sys
import numpy as np
import rasterio as rio
from rasterio.transform import from_origin
from rasterio.warp import reproject, Resampling
from acquire import ROOT,cfg
from model import project

DEM=ROOT/'data/yuzey_30m.tif'
SOURCE='https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N41_00_E032_00_DEM/Copernicus_DSM_COG_10_N41_00_E032_00_DEM.tif'
CREDIT='produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved.'

def crop(path):
    s,w,n,e=cfg['bbox']
    corners=[project(lon,lat) for lon in [w,e] for lat in [s,n]]
    x,y=zip(*corners)
    transform=from_origin(min(x)-60,max(y)+60,30,30)
    with rio.open(path) as src,rio.open(DEM,'w',driver='GTiff',count=1,dtype='float32',
        width=math.ceil((max(x)-min(x))/30)+4,height=math.ceil((max(y)-min(y))/30)+4,
        transform=transform,crs=cfg['crs'],compress='deflate',nodata=-9999) as dst:
        reproject(rio.band(src,1),rio.band(dst,1),resampling=Resampling.bilinear)
        dst.update_tags(source=SOURCE,credit=CREDIT)

def profiles(routes,links,tags):
    samples,stats=[],[]
    with rio.open(DEM) as ds:
        assert ds.crs.to_string()==cfg['crs']
        grid=ds.read(1,masked=True)
        def elevation(q):
            x,y=(~ds.transform)*(q.x,q.y)
            j,i=math.floor(x-.5),math.floor(y-.5)
            a,b=x-.5-j,y-.5-i
            tile=grid[i:i+2,j:j+2]
            if tile.shape!=(2,2) or np.ma.is_masked(tile):return None
            return round(float(np.array([1-b,b])@tile.data@np.array([1-a,a])),2)
        for r in routes:
            rid,g=r['rota'],r['geometry']
            structures=[]
            pos=0
            for e in links:
                if e['rota']!=rid:continue
                for tag in ('bridge','tunnel'):
                    if tags[e['osm_id']].get(tag,'no')!='no':
                        structures.append((pos,pos+e['metre'],tag))
                pos+=e['metre']
            for step in cfg['profil_aralik_m']:
                prev=None
                prev_d=0
                total=weighted=up=0
                for d in [*range(0,math.ceil(g.length),step),g.length]:
                    z=elevation(g.interpolate(d))
                    flags=sorted({name for start,end,name in structures if start<d and end>prev_d})
                    length=d-prev_d
                    grade=None
                    if not flags and z is not None and prev is not None and length>=step/2:
                        grade=100*(z-prev)/length
                        total+=length
                        weighted+=abs(grade)*length
                        up+=max(0,z-prev)
                    samples.append(dict(rota=rid,adim=step,mesafe_m=d,kot_m=z,egim_pct=grade,
                                        yapi='+'.join(flags)))
                    prev,prev_d=z,d
                stats.append(dict(rota=rid,adim=step,gecerli_m=total,
                    ort_mutlak_pct=weighted/total if total else None,yukselme_m=up if total else None))
    return samples,stats

if __name__=='__main__':
    crop(Path(sys.argv[1]))
