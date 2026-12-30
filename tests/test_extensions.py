"""Yayımlanan kesit, ek analizler ve taşınabilir proje için bütünlük testleri."""
import csv,math,sys,unittest
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile
import geopandas as gpd
import rasterio as rio

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'sonuclar'

def rows(name):
    with (OUT/name).open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))

class TestExtensions(unittest.TestCase):
    def test_traffic(self):
        with (ROOT/'data/kgm.csv').open(encoding='utf8') as f:
            data=list(csv.DictReader(f))
        keys={(r['yil'],r['kod'],r['dilim']) for r in data}
        self.assertEqual(len(keys),7)
        self.assertNotIn(('2025','78-04','0'),keys)
        self.assertEqual([int(r['toplam']) for r in data],[33352,14543,11424,21010,38073,15903,12686])
        for r in data:
            self.assertEqual(sum(int(r[k]) for k in ('otomobil','orta_ticari','otobus','kamyon','cekici_romork')),int(r['toplam']))
            if r['yontem']=='Tahmin':self.assertEqual(r['yil'],'2023')

    def test_profile_and_omissions(self):
        samples=rows('profil.csv')
        stats=rows('egim.csv')
        with rio.open(ROOT/'data/yuzey_30m.tif') as src:
            self.assertEqual(src.crs.to_epsg(),32636)
            self.assertEqual(src.res,(30,30))
        for r in rows('olcumler.csv'):
            for step in ['100','200']:
                group=[p for p in samples if p['rota']==r['rota'] and p['adim']==step]
                self.assertEqual(float(group[0]['mesafe_m']),0)
                self.assertAlmostEqual(float(group[-1]['mesafe_m']),float(r['km'])*1000,2)
                for p in group:
                    self.assertTrue(math.isfinite(float(p['kot_m'])))
                    if p['yapi']:self.assertEqual(p['egim_pct'],'')
                result=next(v for v in stats if v['rota']==r['rota'] and v['adim']==step)
                self.assertGreater(float(result['gecerli_m']),0)
                self.assertLess(float(result['gecerli_m']),float(r['km'])*1000)

    def test_water_and_access(self):
        access=rows('erisim.csv')
        water=rows('su_inceleme.csv')
        for r in rows('olcumler.csv'):
            for source,key in [(access,'km'),(water,'su100_km')]:
                group=[p for p in source if p['rota']==r['rota']]
                self.assertAlmostEqual(sum(float(v['metre']) for v in group),float(r[key])*1000,2)
            self.assertTrue(all(p['hgv']=='bilinmiyor' and p['acik_hgv_ile_od']=='False' for p in access))
            self.assertTrue(all(p['akarsu'] for p in water))

    def test_project_references(self):
        with ZipFile(OUT/'karabuk.qgz') as z:
            root=ET.fromstring(z.read('karabuk.qgs'))
        layers=set(gpd.list_layers(OUT/'karabuk.gpkg')['name'])
        self.assertEqual(len(layers),16)
        used=set()
        for source in root.findall('./projectlayers/maplayer/datasource'):
            path,layer,*condition=source.text.split('|')
            self.assertEqual(path,'./karabuk.gpkg')
            name=layer.split('=')[1]
            self.assertIn(name,layers)
            used.add(name)
            if condition:
                selected=gpd.read_file(OUT/path,layer=name,where=condition[0].removeprefix('subset='))
                self.assertFalse(selected.empty)
        self.assertEqual(used,layers)
        self.assertEqual({x.text for x in root.findall('./projectlayers/maplayer/id')},
                         {x.attrib['id'] for x in root.iter('layer-tree-layer')})
        self.assertTrue((OUT/'rapor.pdf').read_bytes().startswith(b'%PDF'))
