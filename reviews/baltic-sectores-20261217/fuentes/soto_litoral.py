from comun import *
from soto_bloques import remate
from dibuja_costera import tierra,cel
import textura,tejido as tx,limpieza_superficie as sup
from optimizar_paa import empacar
from territorio_detalle import hidrografia
from lectura_corrientes import plano_agua
K0=D/'piel9';T0=D/'O1';K1=D/'piel10';ULT=D/'optima4'
def load_entorno():
 t=np.load(T0/'altura_prueba.npy');assert code(t.tobytes())==read(T0/'bajos.json')['alturas']
 with np.load(B/'zonacosta.npz')as u:N=u['agua'];zona=u['zona'];dc=u['dc']
 with np.load(B/'litoral.npz')as u:real=u['y']
 with np.load(B/'situacion.npz')as r:
  fijos=np.logical_or.reduce([r[k].astype(bool)for k in('apoyos','firme','tren')])
  sensible=r['reserva']|r['navegable']|r['isla']|r['nucleo']
  sensible=sensible.astype(bool)|(r['dvial']<8.5)|(r['dtren']<8.5)
 wet=np.asarray(Image.open(gis/'worldcover_2021_3857.tif'))==90
 with np.load(B/'zonasv.npz')as r:sensible|=r['respeto'].astype(bool)
 valido=(abs(dc)<32)&(abs(real-N)<.002)&(zona>0)&~fijos
 valido[[0,-1]]=False;valido[:,[0,-1]]=False
 assert np.isin(zona[valido],[1,2,3,4]).all()
 # Sólo cartografiar cubierta terrestre sobre una orilla acreditada con agua física.
 print('Celdas costeras',int(valido.sum()),flush=True)
 return dict(t=t,zona=zona,nivel=N,hum=wet,sensible=sensible|wet,uso=valido)
def faja(xx,zz):
 return .53*np.sin(.768*xx+.27*zz)+.26*np.cos(1.11*zz-.479*xx)+.21*np.cos(.21*xx-.297*zz)
def filtro(a,b,g):
 t=np.clip((g-a)/(b-a),0,1);return t*t*(3.-2.*t)
def parches(datos):
 jj,ii=np.where(datos['uso'])
 indices=(ii//64+(jj//64)*32).clip(0,1023)
 etiquetas=np.unique(indices)
 # Incluir el vecino de cada tesela si un píxel crítico cae sobre su borde de 1 m.
 etiquetas=set(np.unique(np.clip((ii[:,None]+[-1,0,1])//64,0,31)[:,:,None]+32*np.clip((jj[:,None]+[-1,0,1])//64,0,31)[:,None,:]).tolist())
 for t in sorted(etiquetas):
  j,i=divmod(t,32)
  col,row=np.meshgrid(i*384+np.arange(384)+.5,12287.5-j*384-np.arange(384));k=cel(np.stack([col,row],2).reshape(-1,2))
  ys,xs=np.where(datos['uso'][k].reshape(384,384))
  if not len(xs):continue
  q=np.column_stack([col[ys,xs],row[ys,xs]])
  a=cel(q);assert datos['uso'][a].all()and np.max(q)<12282
  z=datos['nivel'][a];h=tierra(datos['t'],q);delta=h-z
  sel=(delta<.636)&(delta>-.98)
  if not sel.any():continue
  ys=ys[sel];xs=xs[sel];q=q[sel];h=h[sel];delta=delta[sel];z=z[sel];a=cel(q)
  # Contrastar con la altura de los triángulos de cada lago y el agua global del golfo.
  y=hidrografia().top(q,.75)
  fuera=(abs(y-z)>.002)|(plano_agua('vista')[0].top(q)>z-.145)
  protegido=datos['sensible'][a]
  zona=datos['zona'][a]
  xx,zz=q.T
  mota=faja(xx,zz);nido=faja(zz*.42,-xx*.42)
  # Espaciar las últimas matas de bosque y dejarlas en pie por encima del alcance de la espuma.
  # La hierba ordinaria se conserva fuera del agua. En el hábitat real sólo se retira la componente forestal sumergida.
  marca=(zona==1)
  t1=np.where(marca,.105,.047)+.033*mota
  t2=np.where(marca,.371,.244)+.132*mota+.082*nido
  r=1.-filtro(t1,np.maximum(t1+.11,t2),delta)
  g=1.-filtro(-.014,np.where(marca,.152,.113)+.049*mota,delta)
  r[protegido&(delta>0.)]=0.
  g[protegido]=0.
  r[fuera]=0.;g[fuera]=0.
  yield i,j,(ys,xs,delta,r,g,protegido,zona,fuera,datos['hum'][a])
def procesar(muestra,buf):
 y,x,d,r,g,s,z,f,h=muestra
 orig=tx.decode(buf,0xff05)
 rgb=orig[:,:,:3].astype(float);goal=rgb.copy()
 tinta=rgb[y,x]
 propuestas=tinta*(1.-np.column_stack([r,g,g]))
 # Un DXT de 4x4 sólo tiene cuatro colores. Si una frontera ya está limpia, se bloquea frente a contaminación.
 fuerza=np.maximum(r,g)
 cambio=np.max(np.abs(propuestas-tinta),1)
 peso=np.zeros((384,384),'B')
 peso[y,x]=np.where((fuerza>.025)&(cambio>.96),np.clip(np.rint(15.*np.sqrt(fuerza)),1,15),0)
 goal[y,x]=propuestas
 def registrar():
  raw,post,_=textura.empaquetar(buf.tobytes(),0xff05,orig,np.uint8(np.rint(goal)),peso)
  return raw,post,post[y,x,:3].astype(float)
 raw,post,obt=registrar()
 # No dejar que la cuantización propague cubierta a los píxeles secos ni degrade hábitat.
 for _ in range(3):
  error=(obt[:,0]>tinta[:,0]+4)|(obt.sum(1)>tinta.sum(1)+7.)|(s&(np.abs(obt[:,1:]-tinta[:,1:]).max(1)>8))
  if not error.any():break
  peso[y[error],x[error]]=0;raw,post,obt=registrar()
 raw,post=remate(muestra,orig,goal,peso,raw,post)
 assert np.array_equal(post,tx.decode(np.frombuffer(raw,'B').reshape(96,96,16),0xff05))
 obt=post[y,x,:3].astype(float)
 assert not np.any((obt[:,0]>tinta[:,0]+4)|(obt.sum(1)>tinta.sum(1)+7.))
 assert np.array_equal(tinta[f|(s&(d>0.))],obt[f|(s&(d>0.))])
 assert np.max(np.abs(obt[s,1:]-tinta[s,1:]),initial=0.)<=8.
 mov=np.any(tinta!=obt,1)
 resumen={}
 for u in np.unique(z):
  k=(z==u)&~f;b=k&(d<=0.)
  resumen[int(u)]=dict(medidos=int(k.sum()),bajo_agua=int(b.sum()),cambiados=int((k&mov).sum()),fondo=int((b&mov).sum()),
    bosque_antes=int(np.sum(b&(tinta[:,0]>45))),bosque_despues=int(np.sum(b&(obt[:,0]>45))),
    borde_seco=int((k&mov&(d>0)).sum()),humedal_seco=int((k&mov&h&(d>0.)).sum()))
 return raw,post,orig,peso,resumen
def ver_fotos(files,q):
 antes=read(E/'bajos-N.json')
 out=defaultdict(list)
 for v,fotos in antes.items():
  for r in fotos:
   x,z=r['xz'];col=int(x);row=12287-int(z)
   i=col//384;j=row//384
   b=tx.decode(files[0][j*96:(j+1)*96,i*96:(i+1)*96],0xff05)
   ny,nx=row%384,col%384
   m=b[ny,nx,:3];h=q['t'];prom=b[max(0,ny-1):ny+2,max(0,nx-1):nx+2,:3].mean((0,1))
   alta=tierra(h,np.array([[x,z]]))[0]
   # Una orilla inclinada mezcla suelo seco y agua en 3x3 m. Evaluar el vecindario sumergido por separado.
   gx,gz=np.meshgrid(col+np.arange(-1,2)+.5,12287.5-row-np.arange(-1,2))
   u=tierra(h,np.stack([gx,gz],axis=-1))
   assert gx[0,0]==i*384+nx-.5 and gz[0,0]==12287.5-j*384-ny+1
   pb=b[ny-1:ny+2,nx-1:nx+2,:3][u<=.75]
   media=pb.mean(0) if len(pb)else np.zeros(3)
   out[v].append(dict(próximo_bajo_agua=media,celdas_agua=len(pb),xz=[x,z],pixel=r['pixel'],suelo=alta,antes=r['mascara'],centro=m,proximo=prom,distancia=r['proximo']['dist']))
   print(v,r['pixel'],round(float(alta),3),r['mascara'],m.tolist(),prom.round().astype(int).tolist(),flush=True)
 return out
def preparar(prueba=True):
 sup.cargar()
 assert sha(D/'tex.dll')=='7f1a1c7d9f32078acfc84f4852f09ad7068fd95000606f6674ab142bc3301ed3'
 files={};areas=read(K0/'areas.json')
 for nom,pin in areas['sha'].items():
  ext=K0/nom
  assert ext.name==nom and nom.endswith('.dxt')
  if nom[0]=='s':continue
  l=int(nom[1]);b=ext.read_bytes();assert code(b)==pin
  if not prueba or not l:files[l]=np.frombuffer(b,dtype='B').reshape(3072>>l,3072>>l,16).copy()
 print('Texturas en memoria',flush=True)
 prev={tuple(q['p']):q['stats'] for q in map(json.loads,(K0/'progreso.ndjson').read_text(encoding="utf-8").splitlines())}
 cnt=defaultdict(Counter)
 total=Counter();q=load_entorno()
 for it,(i,j,muestra)in enumerate(parches(q)):
  tipo,ori=tx.cortar(i,j,'m');assert tipo==0xff05
  for l in sorted(files):
   n=96>>l;buf=files[l][j*n:(j+1)*n,i*n:(i+1)*n]
   if not l:
    raw,post,before,peso,rs=procesar(muestra,buf)
    dif=post[:,:,:3].astype(np.int16)-before[:,:,:3].astype(np.int16)
    puntos=int(np.any(dif,2).sum());prev[i,j]['litoral_m2']=puntos
    for k,u in rs.items():cnt[k].update(u)
   else:
    before=tx.decode(buf,tipo);u=1<<l;r=384//u
    delta=dif.reshape(r,u,r,u,3).sum((1,3),dtype='i')/(u*u)
    goal=np.uint8(np.rint(np.clip(before[:,:,:3]+delta,0,255)))
    peso=peso.reshape(r,2,r,2).max((1,3))
    peso=np.where((abs(delta).max(2)>=1.94),peso,0).astype('B')
    raw,post,_=textura.empaquetar(buf.tobytes(),tipo,before,goal,peso)
   buf[:]=np.frombuffer(raw,'B').reshape(buf.shape)
   if not l:
    prev[i,j]['m']=int(np.any(post!=tx.decode(ori[0],tipo),2).sum());prev[i,j]['m_bloques']=int(np.any(buf!=ori[l],2).sum())
  if not(it%50):print('Costeras',it,(i,j),sum(k['cambiados']for k in cnt.values()),flush=True)
 for k,v in sorted(cnt.items()):print(k,dict(v),flush=True);total.update(v)
 fotos=ver_fotos(files,q)
 if prueba:return
 assert total['humedal_seco']==0 and total['bosque_despues']<total['bosque_antes']*.17
 assert set(cnt)=={1,2,3,4}
 for v,rows in fotos.items():
  for p in rows:
   if p['suelo']<=.75:assert int(p['centro'][0])<=45 and p['celdas_agua']>0 and float(p['próximo_bajo_agua'][0])<=45,p
 K1.mkdir(exist_ok=True)
 for nom,pin in areas['sha'].items():
  if nom[0]=='s':
   if not (K1/nom).exists():os.link(K0/nom,K1/nom)
   assert (K0/nom).samefile(K1/nom)and sha(K1/nom)==pin
  else:put(K1/nom,files[int(nom[1])].tobytes())
 stats=Counter()
 for u in prev.values():stats.update(u)
 assert total['cambiados']==stats['litoral_m2']
 put(K1/'progreso.ndjson',(''.join(json.dumps(dict(p=k,stats=v))+'\n'for k,v in prev.items())).encode('utf-8'))
 srcf=read(K0/'fuentes.json')
 srcf['fuentes'][Path(__file__).name]=sha(Path(__file__))
 srcf['fuentes']['soto_bloques.py']=sha(Path(__file__).with_name('soto_bloques.py'))
 srcf.update(litoral=dict(costas=cnt,total=total,puntos=fotos,altura=code(q['t'].tobytes())),base_litoral=sha(K0/'areas.json'))
 save(K1/'fuentes.json',srcf)
 save(K1/'areas.json',dict(areas=stats,sha={p.name:sha(p)for p in K1.glob('*.dxt')}))
 save(E/'sotobosque-litoral.json',srcf['litoral'])
if __name__=='__main__':
 if 'prueba'in sys.argv:preparar()
 else:
  if not(K1/'areas.json').exists():preparar(False)
  else:sup.cargar()
  if not(K1/'piezas.json').exists():sup.revestir(K1)
  if not(ULT/'piezas.json').exists():empacar(K1,ULT)
  if not(ULT/'texturas.json').exists():sup.comparar(ULT)
