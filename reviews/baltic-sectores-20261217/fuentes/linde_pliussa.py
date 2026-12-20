import borde_linde as ladera
from binarizar_vuelta import *
from color_pliussa import imagen,pixeles
from validar_vuelta import ensayar
def preparar():
 o,t,antes,despues,ctl=ladera.muestra()
 assert ctl['cima_ahora']['resto_cima']<.07 and ctl['cima_ahora']['contracuesta_m']<.10
 assert ctl['dist_roca_m']>.8 and ctl['dist_plantas_m']>4. and ctl['al_agua']>.45
 base=D/'p_cauce';dest=D/'p_linde';dest.mkdir(exist_ok=True)
 origen=base/'Pliussa-fuente.npz'
 control0=read(base/'puntos.json')
 assert sha(origen)==control0['modelo']
 final=dest/origen.name
 with np.load(origen)as u:
  assert np.array_equal(u['r'],antes)
  data={k:u[k]if k!='r'else despues for k in u.files}
 if not final.exists():np.savez_compressed(final,**data)
 with np.load(final)as x:assert all(np.array_equal(x[k],data[k])for k in data)
 control0.update(modelo=sha(final),cresta=ctl,modelo_antes=sha(origen))
 save(dest/'puntos.json',control0)
 put(dest/'altura_prueba.npy',(base/'altura_prueba.npy').read_bytes())
 copia=read(base/'texturas.json')
 for n,h in copia['archivos'].items():
  p=base/'project'/n
  assert sha(p)==h
  if not p.name.endswith('_mc.paa'):put(dest/'project'/n,p.read_bytes())
 for f in (base/'pesos').glob('*.png'):
  if not f.name.endswith('_mc.png'):put(dest/'pesos'/f.name,f.read_bytes())
 # Reducir la diferencia fría en los parches de grava expuestos a la sombra de los dos taludes.
 nombre=world+'/streams/data/pliussa_alto_mc.paa'
 orig=np.array(Image.open(base/'pesos/pliussa_alto_mc.png'),float)
 ini=pixeles((base/'project'/nombre).read_bytes())
 rgb=orig[:,:,:3];aa=orig[:,:,3]
 rgb*=np.array([1.13,1.005,.939])[None,None,:]
 rgb+=np.array([1.3,1.1,1.2])[None,None,:]
 x,post=imagen(dest,nombre,np.uint8(np.rint(orig.clip(0,255))))
 assert post.shape==ini.shape and np.array_equal(post[:,:,3],ini[:,:,3])
 copia['archivos'][nombre]=x['paa'];copia['macro']=x
 save(dest/'texturas.json',copia)
 calcular(D/'sol_linde',patron,.00788,crudo=dest.name)
def sur(root):
 o=Curso(s14);n=512;w=96.;cx,cz=centro(o)
 base=D/'vuelta';ruta=world+'/streams/data/surpaso14_mc.paa'
 antiguo=read(base/'matiz.json');assert antiguo['ruta']==ruta and antiguo['despues']==sha(base/'project'/ruta)
 y=np.array(Image.open(base/'pesos/surpaso14_mc.png'),float);p=y[:,:,:3]
 xx,zz=np.meshgrid(cx+(np.arange(n)+.5-.5*n)*(w/n),cz-(np.arange(n)+.5-.5*n)*(w/n))
 # Lugares estimados por reproyección de V27 junto a la línea exterior del ODOL.
 # Conservar el grano de la textura y corregir el tinte sin tocar el canal de opacidad.
 def parche(x,z,sx,sz):
  return (1.-mix(np.hypot((xx-x)/sx,(zz-z)/sz),.43,1.37))[:,:,None]
 sombra=parche(5906.94,1492.35,1.49,2.38)
 oeste=parche(5913.34,1492.4,1.78,4.27)
 claro=parche(5907.9,1485.41,2.3,4.14)
 p+=oeste*[14.3,9.3,3.8]+claro*[20.6,10.6,13.3]+sombra*[1.8,-8.4,-12.1]
 x,post=imagen(root,ruta,np.uint8(np.rint(y.clip(0,255))))
 tex=pixeles((base/'project'/ruta).read_bytes())
 assert post.shape==tex.shape and np.array_equal(tex[:,:,3],post[:,:,3])
 a=((post!=tex).any(2)&(post[:,:,3]>0.)).sum()*(w/n)**2
 save(root/'matiz.json',dict(ruta=ruta,antes=antiguo['antes'],intermedio=antiguo['despues'],despues=x['paa'],m2=a,detalle=x))
 print('Pátina',a,x['paa'],flush=True)
def nativo():
 generar_alto('p_linde','linde','sol_linde')
 root=D/'linde';old=D/'vuelta';sur(root)
 for n in ('altura_prueba.npy','wrp.json','control_terreno.json'):put(root/n,(old/n).read_bytes())
 with np.load(old/'Pliussa-lectura.npz')as a,np.load(root/'Pliussa-lectura.npz')as b:
  for n in ('vista','agua'):
   assert a[n].shape==b[n].shape
   def canon(r):return sorted(tuple(x)for x in r.reshape(-1,9))
   assert canon(a[n])==canon(b[n]),n
  o=Vuelta()
  t=np.load(root/'altura_prueba.npy')
  datos=ladera.control(o,t,a['gravaV'],b['gravaV'])
  assert datos['cima_ahora']['resto_cima']<.07
  assert datos['expuesta_antes_m2']-datos['expuesta_luego_m2']>218.
  assert datos['dist_roca_m']>.8 and datos['dist_plantas_m']>4. and datos['al_agua']>.45
  save(root/'rebaje.json',datos)
 print('Agua de vista y contacto idéntica.',flush=True)
def medir():
 ensayar('linde')
 root=D/'linde'
 with np.load(root/'dibujo.npz')as a,np.load(D/'vuelta/dibujo.npz')as b:
  assert np.array_equal(a['Pliussa'],b['Pliussa'])
 assert read(root/'control_cauces.json')['rocas']==read(D/'vuelta/control_cauces.json')['rocas']
 print('Mismas cuatro rocas y huella de agua',flush=True)
