from comun import *
def preparar_gis():
 import pyproj
 ref=read(W/'evidence/coordinate-contract.json')
 xmin,ymin,x1,y1=ref['source_bounds'];s=ref['source_to_game_scale']
 assert ref['source_crs']=='EPSG:3857'and abs(s*(x1-xmin)-12288)<1e-6
 tra=pyproj.Transformer.from_crs(4326,3857,always_xy=True)
 raw=gis/'osm_places_wgs84.geojson'
 j=read(raw);arr=[]
 for f in j['features']:
  if f['geometry']['type']!='Point':continue
  x,y=tra.transform(*f['geometry']['coordinates'][:2])
  a,b=(x-xmin)*s,(y-ymin)*s
  if 0<=a<12288 and 0<=b<12288:arr.append([round(a,3),round(b,3),f['properties']])
 print('lugares',len(arr),arr[:1],flush=True)
 save(D/'pueblos.json',dict(sha=sha(raw),atribucion='© OpenStreetMap contributors · ODbL 1.0',puntos=arr))
 with open('E:/DayZ-Baltic-Build/vanilla-tricks-20261013/data/chernarus_objects.csv','r',encoding='utf-8-sig',newline='')as f:
  import csv
  anchor=next(csv.DictReader(f));save(D/'testigo.json',anchor);print('ancla',list(anchor),flush=True)
 for name in ['__init__.py','lzokay.pyd']:
  p=Path('E:/codex-tmp/baltic-natural-1512/micros/lzokay')/name
  t=p.read_bytes()
  if name.endswith('.pyd'):assert code(t)=='b902460a36f966e675685a4d2cd57e3d4b2cf3bd6b1bfd50c22f26834b432462'
  put(D/'micros/lzokay'/name,t)
 print('geo OK',limite())
if __name__=='__main__':preparar_gis()
