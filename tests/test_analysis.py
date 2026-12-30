"""30.12.2026 veri kesiti için bütünlük ve regresyon kontrolleri."""
import csv,sys,unittest,sqlite3
from pathlib import Path
import geopandas as gpd
from pyproj import Geod
from shapely import Point
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from acquire import read,cfg,ROOT
from model import prepare,solve

class TestAnalysis(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data=read()
        cls.L,cls.G=prepare(cls.data)
        cls.rows,cls.choices,cls.links,_=solve(cls.L,cls.G)
        cls.out=ROOT/'sonuclar'
        cls.db=cls.out/'karabuk.gpkg'

    def test_connectivity(self):
        roads={i['id']:i for i in self.data['elements'] if 'highway' in i.get('tags',{})}
        for r in self.rows:
            path=[e for e in self.links if e['rota']==r['rota']]
            node=cfg['origins'][r['senaryo']]
            for e in path:
                self.assertEqual(node,e['u'])
                w=roads[e['osm_id']]
                tags=w['tags']
                self.assertNotIn(tags.get('access'),['permit','no','private'])
                self.assertIsNone(tags.get('hgv'))
                if tags.get('oneway')=='yes':
                    self.assertIn((e['u'],e['v']),zip(w['nodes'],w['nodes'][1:]))
                node=e['v']
            self.assertEqual(node,cfg['destination'])
            self.assertAlmostEqual(r['km']*1000,sum(x['metre'] for x in path),5)

    def test_proximity(self):
        for r in self.rows:
            for key,radii in cfg['radii'].items():
                pct=[r[key+str(x)+'_pct'] for x in radii]
                self.assertEqual(pct,sorted(pct))
                self.assertTrue(all(0<=p<=100 for p in pct))
            if r['rota'].endswith('1'):
                self.assertLess(r['ortak_pct'],80)
                self.assertGreater(r['km_fark'],0)
                self.assertLess(r['hassas100_km_fark'],0)
                self.assertGreater(r['konut100_km_fark'],0)
    def test_profiles(self):
        self.assertEqual([r['rota'] for r in self.rows],['K0','K1','O0','O1'])
        for c in self.choices:
            self.assertTrue(c['birebir'])
            self.assertEqual(c['grup'],c['senaryo']+('0' if c['model'] in ('Mesafe','Sınıfsız') else '1'))
    def test_outputs(self):
        with sqlite3.connect(self.db) as con:
            self.assertEqual(con.execute('PRAGMA integrity_check').fetchone()[0],'ok')
        with (self.out/'olcumler.csv').open(encoding='utf-8-sig') as f:
            rows=list(csv.DictReader(f))
        self.assertEqual(len(rows),4)
        routes=gpd.read_file(self.db,layer='rotalar').set_index('rota')
        near=gpd.read_file(self.db,layer='yakin_kesimler')
        self.assertEqual(routes.crs.to_epsg(),32636)
        geo=gpd.read_file(self.out/'rotalar.geojson').set_index('rota')
        self.assertEqual(geo.crs.to_epsg(),4326)
        for row,record in zip(self.rows,rows):
            rid=row['rota']
            g=routes.loc[rid].geometry
            self.assertTrue(g.is_valid and g.is_simple)
            self.assertTrue(Point(g.coords[0]).equals(Point(self.G.nodes[cfg['origins'][row['senaryo']]]['xy'])))
            self.assertAlmostEqual(g.length,float(record['km'])*1000,2)
            ellipsoid=Geod(ellps='WGS84').geometry_length(geo.loc[rid].geometry)
            self.assertLess(abs(g.length/ellipsoid-1),.001)
            for key in ['konut100','su100','hassas100']:
                cut=near[(near.rota==rid)&(near.tur==key)]
                self.assertAlmostEqual(cut.length.sum(),row[key+'_km']*1000,4)
if __name__=='__main__':unittest.main()
