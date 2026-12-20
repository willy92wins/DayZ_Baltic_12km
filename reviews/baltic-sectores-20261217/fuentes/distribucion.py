from comun import *
import csv,pyproj,base64,html
from copy import deepcopy
from pyproj import Transformer
escala=read(W/'evidence/coordinate-contract.json')
assert escala['source_crs']=='EPSG:3857' and escala['game_size_m']==12288
xmin,ymin,mx,my=escala['source_bounds'];s=escala['source_to_game_scale']
osm=read(D/'pueblos.json')
assert osm['sha']==sha(gis/'osm_places_wgs84.geojson')
inversa=Transformer.from_crs(3857,4326,always_xy=True)
directa=Transformer.from_crs(4326,3857,always_xy=True)
def mundo(q):
 x,z=q;lon,lat=inversa.transform(xmin+x/s,ymin+z/s)
 p=[round(lon,8),round(lat,8)]
 a,b=directa.transform(*p);assert max(abs((a-xmin)*s-x),abs((b-ymin)*s-z))<.0005
 return p
def coma(v):
 if isinstance(v,float):return str(v).replace('.',',')
 return v
def tabla(f,rows):
 buf=io.StringIO(newline='');w=csv.DictWriter(buf,fieldnames=list(rows[0]),delimiter=';',lineterminator='\r\n')
 w.writeheader()
 for r in rows:w.writerow({k:coma(v)for k,v in r.items()})
 return put(f,buf.getvalue().encode('utf-8-sig'))
def compacto(v):return json.dumps(v,ensure_ascii=False,separators=(',',':'),allow_nan=False)
def materiales(root,rev):
 # Pueblos y POI son datos de diseño. Se mantienen los nodos OSM originales como una capa distinta.
 lotes=read(root/('reparto'+rev+'.json'));puertas=read(root/('llegadas'+rev+'.json'))
 meta=read(root/(pack+'.json'));wrp=meta['mundo'];out=root/'plano';out.mkdir(exist_ok=True)
 shap=[];reg=[];urb=[];detalle=[]
 def feature(n,g,p,prop):
  co=mundo(p) if g=='Point'else [mundo(k)for k in p]
  shap.append(dict(type='Feature',id=n,geometry=dict(type=g,coordinates=co),properties=prop))
 nodos={meta['osm_id']:[a,b]for a,b,meta in osm['puntos']}
 for l in lotes:
  id=l['id'];ficha=dict(id=id,nombre=l['nombre'],tipo=l['tipo'],grupo=l['grupo'])
  if l['osm']:
   assert nodos[l['osm']]==l['ref']
   feature(id+'.osm','Point',l['ref'],dict(**ficha,capa='referencia OSM',rotulo=l['etiqueta'],ref_osm=l['osm'],x=l['ref'][0],z=l['ref'][1]))
  for k,o in zip(['A','B','C'],[l]+l['variantes']):
   x,z=o['p'];gx,gz=o['enlace'];a,b=mundo(o['p']);rot=o['orientacion']if o['clase']!='lancha'else ''
   row=dict(**ficha,opcion=k,propuesta='sí' if k=='A'else 'alternativa',sector=o['sector'],x=x,y=o['y'],z=z,entrada=o['clase'],llegada_m=o['acceso'],
      enlace_x=gx,enlace_z=gz,orientacion_grados=rot,desnivel_local_m=o['desnivel'],pendiente_acceso_pct=o['pendiente'],
      distancia_al_agua_aprox_m=o['agua'],distancia_al_tren_m=o['ferro'],arboles_r8_m=o['arboles'],ejemplares_r8_m=o['vegetacion8'],pies_a_2_5_m_acceso=o['revisar'],
      paso_libre_lateral_m_hasta_8=o.get('paso_libre',''),ramas_lateral_m_hasta_8=o.get('ramaje',''),ref_osm=l['osm'],rotulo_osm=l['etiqueta'],origen_x=l['ref'][0],origen_z=l['ref'][1],
      ajuste_m=o['delta'],lon=a,lat=b,tb_x=x+escala['tb_origin'][0],tb_y=z+escala['tb_origin'][1],nota=l['nota'])
   reg.append(row)
   feature(id+'.'+k,'Point',o['p'],dict(capa='propuesta '+k,**row))
   if k=='A'and o['clase']!='lancha':
    feature(id+'.paso','LineString',o['tramo'],dict(**ficha,capa='acceso corto propuesto',longitud=o['acceso']))
   if k=='A'and id in puertas:
    p=puertas[id]
    assert p['p'][0]==o['p']and p['p'][-1]==p['inicio']
    descr=dict(**ficha,sector=o['sector'],entrada_x=p['inicio'][0],entrada_y=p['cota'],entrada_z=p['inicio'][1],longitud_a_pie_m=p['metros'],desnivel_m=p['desnivel'],
       pendiente_max_local_pct=p['pendiente'],eje_existente_pct=p['por_camino'],arboles_y_troncos_radio_1_6=p['pies'],otros_radio_1_6=p['arbustos'],pasos_ferroviarios=len(p['pasos']),salto_arcen_cm=p['borde_cm'],
       paso_libre_lateral_m_hasta_8=p.get('paso_libre',''),ramas_lateral_m_hasta_8=p.get('ramaje',''),raiz_m_hasta_8=p.get('raiz',''),observacion='Cuesta corta a pie' if p['pendiente']>16 else '')
    urb.append(descr)
    feature(id+'.entrada','LineString',p['p'][::-1],dict(capa='llegada a pie propuesta',**descr))
    feature(id+'.canto','Point',p['inicio'],dict(capa='borde real de carretera',**ficha))
    for j,f in enumerate(p['p'][::-1]):detalle.append(dict(id=id,punto=j+1,x=f[0],z=f[1]))
 assert (len(reg),len(urb),len(lotes),len({x['id']for x in shap}),len(shap))==(222,14,74,370,370)
 geo=dict(type='FeatureCollection',name='Baltic · propuesta de distribución',attribution=osm['atribucion']+' · https://www.openstreetmap.org/copyright',features=shap)
 tabla(out/'01-Implantacion.csv',[r for r in reg if r['opcion']=='A'])
 tabla(out/'02-Variantes.csv',reg)
 tabla(out/'03-Entradas.csv',urb)
 tabla(out/'04-Recorridos.csv',detalle)
 put(out/'05-Propuestas.geojson',compacto(geo).encode('utf8'))
 save(out/'06-Plano-local.json',dict(estado='propuesta editable',unidad='metros locales X al este, Z al norte, Y altura del mundo',mapa=meta['mapa'],mundo=wrp,
   osm=dict(credito=osm['atribucion'],origen=osm['sha']),dimensiones=[12288,12288],metadatos=escala,propuestas=lotes,llegadas=puertas))
 tabla(out/'07-Sectores.csv',[{k:v for k,v in r.items()if k!='desglose_m'} for r in read(root/'perfiles.json')['sectores']])
 print('editables',len(reg),len(urb),len(shap),'tipos',Counter(v['tipo']for v in lotes),flush=True)
 return out
if __name__=='__main__':materiales(D/sys.argv[1],sys.argv[2])
