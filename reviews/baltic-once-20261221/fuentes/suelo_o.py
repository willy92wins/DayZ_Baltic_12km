"""Despejar la cubierta vegetal de las salas y umbrales, con el contorno Roadway de cada planta baja."""
from encaje_o import *
import tierra_n as tn, area_n
from huellas20 import teselas
def huellas():
 lista=[]
 for k in REFS:
  if k=='GR01':continue  # La plataforma ya descansa en la pista de grava.
  if k=='AL01':
   # V43. Sólo el pasillo de servicio entre las patas. Las colmenas quedan en la pradera.
   p=ficha(k)
   tr=np.array([[.09,-2.61],[0,-1.45],[-.04,-.2],[0.,1.66],[.12,2.1]])
   linea=sh.LineString(tr@mat(p['giro'])[::2,::2]+p['p'])
   lista.append((k+'-pasillo',linea,.84,.83,np.array([86.,83.,60.])))
   continue
  p=ficha(k);o=dato(k);f=forma(k)
  v=f.mundo(np.asarray(o['pose']),'W')
  tris=v[f.f['W']]
  bruto=tris[tris[:,:,1].max(1)<p['origen'][1]+.29]
  assert len(bruto)>0
  cuerpo=sh.union_all(sh.polygons(bruto[:,:,::2]),grid_size=.003)
  assert cuerpo.is_valid and cuerpo.area>p['ancho']*p['fondo']*.36,(k,cuerpo.area)
  tono=tn.COLOR.get(p['k'],np.array([100.,90.,72.]))
  lista.append((k+'-sala',cuerpo,.51,.88,tono-8.))
  for j,(tra,pu) in enumerate(zip(p['accesos'],p['soleras'],strict=True)):
   senda=sh.LineString(np.asarray(tra)[:,::2])
   assert cuerpo.distance(sh.Point(senda.coords[0]))<.01
   ancho=pu['ancho']
   boca=sh.LineString([senda.coords[0],senda.interpolate(1.).coords[0]])
   lista.append((k+'-puerta'+str(j),boca,max(.94,ancho*.5),.79,tono-6.))
   lista.append((k+'-paso'+str(j),senda,min(.86,ancho*.34)if not j else min(.62,ancho*.31),.9,tono-7.-3.*j))
 return lista
def base_suelo():
 # tierra_n.py:49-87, suelo20.py:capas y suelo_calle_k.py:77. La entrada es el PBO de Localidades.
 lista=huellas()
 assert len(lista)==46
 so=tn.so
 so.PAR=teselas(lista,so.sk.ancho)
 so.BASE=T/'base';so.PARENT=MP;so.Z=T;so.zonas=lambda:lista
 so.capas.cache_clear()
 assert so.PBO==PBO and read(T/'base/verificado.json')['pbo']==M['archivos']
 area_n.utilizar(mundo().h.copy())
 so.pintar=tn.pintar
 so.sk.inputs=so.capas;so.sk.pintar=so.pintar
 return so,lista
def aplicar(suelo):
 assert re.fullmatch('pisos[0-9]{2}',suelo)
 so,lista=base_suelo()
 print('Sectores',len(so.PAR),flush=True)
 raiz=T/suelo;so.preparar(raiz)
 obj=read(raiz/'capas.json');d=obj['capas']
 assert obj['antes']==MP and all(not x['exterior']and sha(raiz/'capas'/n)==x['despues']for n,x in d.items())
 # Volver a leer el canal de cobertura aun en bloques que ya estaban libres de hierba.
 cubiertas={}
 for i,j in sorted(so.PAR):
  zonas={}
  for l in 'ms':
   n,raw=so.capas()[i,j,l]
   if n in d:
    assert code(raw)==d[n]['antes']
    raw=(raiz/'capas'/n).read_bytes()
   tipo,_,_,mips=so.sk.extraer(raw)
   zonas[l]=so.sk.decode(mips[0],tipo)
  _,_,w,_,_,test,marcas=tn.pintar(i,j,zonas['m'],zonas['s'])
  for tag,mask in marcas.items():
   a=zonas['m'][mask,:3]
   v=cubiertas.setdefault(tag,[0,0,0])
   v[0]+=len(a);v[1]=max(v[1],int(a.max()));v[2]+=int(np.sum(a.max(1)>30))
 assert all(k+'-sala'in cubiertas for k in REFS if k not in EX)
 assert not any(c[2]for c in cubiertas.values()),cubiertas
 assert not set(k for k,*_ in lista)-set(cubiertas),set(k for k,*_ in lista)-set(cubiertas)
 z=dict(padre=MP,capas=sha(raiz/'capas.json'),limites={k:p.bounds for k,p,*_ in lista},cobertura=cubiertas)
 guardar(raiz/'pisos.json',z)
 print('Capas',len(d),'píxeles',sum(x['pixeles']for x in d.values()),'no cubiertos',sorted(set(k for k,*_ in lista)-set(cubiertas)))
 print('Interior, máximos y remanente',[(k,c)for k,c in cubiertas.items()if '-sala'in k or c[2]])
if __name__=='__main__':aplicar(sys.argv[1])
