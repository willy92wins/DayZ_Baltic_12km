"""Muestras del cauce en coordenadas del mundo. Solo geometría de terreno y lámina de Baltic."""
from cauce_n import *
from paquete_n import cargar_w
import base64
from visor_n import pagina
LIMITE=(7770,6636,8076,6876)
CENTRO=np.array([7920.,NIVEL,6762.])
def recortar(t):
 x,z,u,v=LIMITE;a=t[:,:,::2]
 return t[((a.max(axis=1)>[x,z])&(a.min(axis=1)<[u,v])).all(1)].astype(float)
def superficie(h):
 x,z,u,v=LIMITE
 X,Z=np.meshgrid(np.arange(x,u+1,6),np.arange(z,v+1,6))
 y=h[2047-Z//6,X//6]
 p=np.stack([X,y,Z],axis=2)
 a=np.stack([p[:-1,:-1],p[:-1,1:],p[1:,:-1],p[1:,1:]],2).reshape(-1,4,3)
 m=a[:,[[0,1,2],[2,1,3]]].reshape(-1,3,3)
 assert np.max(np.abs(cota(h,m[:,:,::2].mean(1))-m[:,:,1].mean(1)))<1.e-6
 return m
def paso(mesh,pt):
 a=pt-mesh[:,0,::2];d=mesh[:,1,::2]-mesh[:,0,::2];e=mesh[:,2,::2]-mesh[:,0,::2]
 cruz=lambda d,e:d[:,0]*e[:,1]-d[:,1]*e[:,0]
 dt=cruz(d,e);m=abs(dt)>1.e-8
 with np.errstate(divide='ignore',invalid='ignore'):
  u=cruz(a,e)/dt;v=cruz(d,a)/dt
 j=m&(u>=-.00001)&(v>=-.00001)&(u+v<=1.00001)
 if not np.any(j):return -100.
 return float(np.max(mesh[j,0,1]*(1.-u[j]-v[j])+mesh[j,1,1]*u[j]+mesh[j,2,1]*v[j]))
def escenas(nativo,ensayo=False):
 p=T/nativo;w=cargar_w(nativo);cam=read(p/'camaras.json');d=read(p/'rio.json')
 firma=code(w.buf);pbo=d['pieza']['pbo']
 assert firma==cam['mundo']==d['mundo']and np.sum(w.h!=H)==108
 assert code(w.h.tobytes())==d['alturas']
 if not ensayo:assert 'huerta'in d['pieza'] and d['control']['huerta']['conjunto_grava']['desajustes_despues']==0
 escena=[];data={};idx={};contenido={}
 def fijar(m):
  assert len(m)and m.ndim==3 and np.isfinite(m).all()
  a=(m-CENTRO).astype('<f4')
  assert abs(a+CENTRO-m).max()<.00001
  key=code(a.tobytes())[:16];s=base64.b64encode(a.tobytes()).decode('ascii')
  assert data.setdefault(key,s)==s
  assert np.array_equal(np.frombuffer(base64.b64decode(s),'<f4').reshape(a.shape),a)
  return key
 for tag,c,h in [('antes','zona02',H),('actual',nativo,w.h)]:
  with np.load(T/c/'cotas-hidricas.npz',allow_pickle=False)as f:
   assert str(f['wrp'])==(E0 if c=='zona02'else firma)
   suelo=superficie(h);grava=recortar(f['grava']);agua=recortar(f['placa'])
   canal=recortar(f['rio'])
   if len(canal):agua=np.concatenate([agua,canal])
   contenido[tag]=(suelo,grava,agua)
   idx[tag]=[fijar(ob)for ob in contenido[tag]]
   print(tag,[len(ob)for ob in contenido[tag]],flush=True)
 a,b=contenido.values()
 delta=1407
 if 'margen'in d['pieza']:
  delta+=d['pieza']['margen']['nuevas']+sum(x['triangulos']for x in d['pieza']['orillas'].values())
 assert len(b[0])==len(a[0]) and len(b[1])-len(a[1])==delta and len(b[2])-len(a[2])==26
 txt=[
 ('El recodo','recodo','El lecho vuelve a unir las seis pozas. Entre los extremos del tramo central la variación del fondo baja de 79 a 5,6 cm.'),
 ('Otra orilla','recodo','Desde la margen opuesta se aprecia la entrada al vado. Oculta el agua para seguir los apoyos de grava bajo el cauce.'),
 ('La huerta','huerta','Una cresta interrumpía el paso. La grava ya tiene apoyo y la ladera del fondo cubre el antiguo borde escalonado.'),
 ('El vivero','vivero','En el estrecho apenas pasaba una lámina superficial. Ahora hay continuidad a 18 cm de profundidad en una franja de 3,76 m.'),
 ('El bosque','codo','La entrada a la curva escondía una punta muy cerrada. Se mantiene la cota del agua y se reparte el giro entre ambas márgenes.'),
 ('La punta oeste','pico','La orilla formaba un pico en el extremo de la huerta. Un cambio de cota permite recuperar la continuidad sin alterar el camino.')]
 for i,(titulo,k,texto) in enumerate(txt):
  if i<5:
   cod,_,mirar,foco=cam['filas'][73+i];assert cod=='V'+str(74+i)
   ojo=np.array(mirar,float)
   assert abs(paso(b[0],ojo[::2])-ojo[1])<.00005
   assert max(paso(z, ojo[::2])for z in b[1:])<ojo[1]-.12
   ojo[1]+=1.55
  else:
   cod='Oeste';foco=[7839.,NIVEL+.05,6699.]
   for x,z in [(7844.,6688.),(7833.,6711.),(7828.,6704.),(7835.,6688.)]:
    y=paso(b[0],np.array([x,z]));ojo=np.array([x,y+1.55,z])
    if max(paso(m, ojo[::2])for m in b[1:])<y-.1:
     t=np.linspace(0,.95,27)[:,None];pts=ojo*(1-t)+np.asarray(foco)*t
     if np.max(cota(w.h,pts[:,::2])-pts[:,1])<-.02:break
   else:raise ValueError('revisar la mirada al oeste')
  if k in ('codo','vivero','pico'):
   giros=[d['quiebros'][k][e]['giros'][0][0]for e in ('antes','vista')]
   texto+=' El quiebro medido pasa de %.1f° a %.1f°.'%tuple(giros)
   texto=re.sub(r'(\d)\.(\d)',r'\1,\2',texto)
  barras=[d['control'if k in ZONAS else'quiebros'][k][c]['0.18']for c in ('antes','vista')]
  x,z,u,v=FRENTE[k]
  escena.append(dict(id=cod,nombre=titulo,zona=k,nota=texto,cam=(ojo-CENTRO).tolist(),foco=(np.array(foco)-CENTRO).tolist(),centro=[(x+u)/2-CENTRO[0],0,(z+v)/2-CENTRO[2]],ancho=max(v-z,u-x),paso=[round(2*l['radio'],2)if l['conexion']else None for l in barras]))
 return dict(mundo=firma,pbo=pbo,base=WP,centro=CENTRO.tolist(),zonas=escena,caras=idx,geo=data)
def exportar(nativo,web,ensayo=False):
 datos=escenas(nativo,ensayo)
 assert not ensayo or web.startswith('prueba')
 destino=OUT if web=='publico'else T/web
 html=pagina.replace('VOLVER_AL_PERFIL','<a href="Orilla.html">Ver plantas y perfiles ↗</a>'if not ensayo else '<small>Estudio</small>').replace('FIRMA_MUNDO',datos['mundo'][:8]).replace('DATOS_DEL_RIO',json.dumps(datos,ensure_ascii=False,separators=(',',':')))
 f=outdata(destino/'Orilla3D.html',html.encode('utf-8'));print('Relieve',sha(f),f.stat().st_size)
if __name__=='__main__':exportar(sys.argv[1],sys.argv[2],len(sys.argv)>3)
