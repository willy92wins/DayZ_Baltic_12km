"""Galería de taller desde el archivo abierto. Separar las referencias de los fotogramas de la visita."""
from kingisepp import *
from PIL import Image
TITULOS={'K01':{'frente':'Fachada del mercado','puerta':'Madera pintada y rótulo','paso':'Cruce hacia la ribera','nave':'Luz bajo las cerchas','balanza':'Balanza y precios','puestos':'El toldo caído','puestos2':'Mostradores del ala oeste','escalera':'Escalera hacia la ribera'},
'K02':{'frente':'Nave de mercancías','via':'Puertas correderas','nave':'El monorraíl y la carga','muelle':'Cajas sobre palés','cable':'Rodillos y bobinas','oficina':'El despacho','patio':'Patio del almacén','paso':'Entrada de personal'}}
def preparar(aut,dest):
 q=[];ver=read(dest/'niveles.json')
 for k,noms in TITULOS.items():
  b=aut/k
  doc=read(b/'inspeccion.json')
  p=b/(k+'_Kingisepp.blend')
  sello=doc['saved_file_sha256']
  assert sello==firma(p)and doc['evaluated_triangles']==ver['obra'][k][0]['triangulos']
  assert not doc['dirty'] and doc['scene']=='Kingisepp '+k
  put(E/'escenas_finales'/k/'inspeccion.json',(b/'inspeccion.json').read_bytes())
  for n,t in noms.items():
   r=read(b/(n+'.json'));a=b/(n+'.png')
   assert r['id']==r['camera']==n and r['artifact_sha256']==sello and r['samples']==16
   bs=a.read_bytes()
   assert code(bs)==r['sha256']
   with Image.open(io.BytesIO(bs))as im:
    assert im.size==(1420,880)and np.asarray(im).std()>12
   u=k+'-'+n
   f=OUT/'Escenas'/(u+'.png')
   put(f,bs)
   assert sha(f)==r['sha256']
   q.append(dict(id=u,titulo=t,sector=k,archivo=f.relative_to(OUT).as_posix(),origen='Blender',sha256=r['sha256'],camara=n,editor=p.name,fuente=sello))
  print(k,len(noms),doc['evaluated_triangles'],sello,flush=True)
 assert len({u['sha256']for u in q})==len(q)==16
 save(E/'estudio-final.json',q)
if __name__=='__main__':preparar(*(Z/t for t in sys.argv[1:]))
