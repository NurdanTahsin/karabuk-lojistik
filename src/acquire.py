from pathlib import Path
import json, gzip, time
import requests

ROOT = Path(__file__).resolve().parents[1]
cfg = json.loads((ROOT/'config.json').read_text('utf8'))
raw = ROOT/'data/osm.json.gz'
query = """[out:json][timeout:120][bbox:%s];
(
 way[highway~"^(motorway|trunk|primary|secondary|tertiary|unclassified|residential|service|living_street)(_link)?$"];
 way[landuse~"^(industrial|residential|forest)$"];
 way[railway=rail];
 way[waterway~"^(river|stream|canal)$"];
 nwr[amenity~"^(school|kindergarten|college|university|hospital|clinic|doctors)$"];
 node[barrier];node[place~"^(town|city|suburb|neighbourhood|village)$"];
 relation[type=restriction];
);
out body geom;""" % ','.join(map(str,cfg['bbox']))

def read():
    if not raw.exists():
        raw.parent.mkdir(exist_ok=True)
        for attempt in range(3):
            try:
                response = requests.get(cfg['url'],params={'data':query},
                    headers={'User-Agent':'KarabukTransportGIS/0.1 (university project; Karabuk, TR)'},timeout=160)
                response.raise_for_status()
                data = response.json()
                if data.get('remark') or not data.get('elements'):
                    raise ValueError(data.get('remark','Eksik OSM yanıtı'))
                raw.write_bytes(gzip.compress(response.content,mtime=0))
                break
            except (requests.RequestException,ValueError) as error:
                if attempt==2: raise RuntimeError('Overpass erişimi başarısız. Depodaki data/osm.json.gz dosyasını geri yükleyin.') from error
                time.sleep(6*(attempt+1))
    return json.loads(gzip.decompress(raw.read_bytes()))

if __name__=='__main__':
    data=read()
    print(data['osm3s'],len(data['elements']))
