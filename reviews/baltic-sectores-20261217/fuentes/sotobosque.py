if __name__=='__main__':
 from origen_pbo_local import disponible,real
 espejo=disponible()
from flexion import *
import limpieza_superficie as sup,tejido as tx,textura
from optimizar_paa import empacar
from respaldo_temporal import real
def parches(alto=False):
 tabla=defaultdict(list);info={}
 for k in (['Pliussa'] if alto else (s13,s14)):
  if alto:
   from pliussa_alto import Vuelta
   o=Vuelta()
  else:o=Curso(k)
  ext=np.floor(o.raw.min(0)).astype(int)-10;mx=np.ceil(o.raw.max(0)).astype(int)+10
  eje=np.stack(np.meshgrid(*[np.arange(a,b) for a,b in zip(ext,mx)]),-1).reshape(-1,2)+.5
  c=celda(*eje.T)
  s,e=o.localizar(eje);d=abs(e);n=ancho0(o,s,np.sign(e))
  t=np.load(D/('p_alto'if alto else 'cauces3')/'altura_prueba.npy');y=suelo(eje,t)
  p=np.load(D/'p_alto/Pliussa-fuente.npz' if alto else D/'cauces3'/(k+'-lectura.npz'))
  agua=Plano(p['v' if alto else 'vista']).top(eje)
  grava=Plano(p['r' if alto else 'gravaV']).top(eje)
  orilla=(agua>np.maximum(y,grava)-.001)
  reserva=hum[c]|rv[c]|campo['tren'][c]|campo['navegable'][c]|campo['firme'][c]|campo['apoyos'][c]|campo['isla'][c]
  libre=(~reserva)&(s>.05)&(s<o.L-.05)&(d<9.3)&(y>1.078)
  a=.57*np.sin(.817*s+.86*e)+.31*np.cos(1.63*s-.78*e)+.12*np.cos(2.4*s-.26*e)
  b=.63*np.cos(.48*s+.58*e)+.37*np.sin(1.6*s+.52*e)
  # Abrir la vena central, conservar manchas de hierba y carrizo a distintas alturas en la orilla.
  limpia=1.-mix(d-n,.056+.083*a,.674+.29*b+.12*a)
  limpia[orilla]=1.
  cerca=sh.distance(o.tablero,sh.points(eje))
  camino=cKDTree(equi(caminos()[o.k],.22)).query(eje)[0]
  lejos=mix(np.minimum(cerca,camino),1.74,2.95)
  fondo=mix(y-o.agua(s),.114,.71)
  sembrar=lejos*mix(d-n,.583+.28*a,2.68+.72*a)*(1.-mix(d,5.74+.74*b,8.48+.65*a))*fondo
  sembrar*=mix(s,1.52,6.52)*(1.-mix(s,o.L-6.78,o.L-1.6))
  # No convertir una playa de grava en una franja regular de hierba.
  mancha=mix(.82*a+.62*b,-.758,.71)
  semilla=sembrar*(.35+.65*mancha)
  usar=libre&((semilla>.037)|(limpia>.016))
  assert not np.any((semilla>0)&orilla)
  for h in np.flatnonzero(libre):
   x0,y0=np.floor(eje[h]).astype(int);y0=12287-y0
   tabla[x0//384,y0//384].append((y0%384,x0%384,k,limpia[h],semilla[h],d[h],orilla[h],usar[h],camino[h],e[h]))
  info[k]=dict(dentro=int(orilla.sum()),cauce=int(np.sum(orilla&libre)),principales=int(np.sum(libre&(d<.82))),fijos=int(np.sum(reserva&orilla)),tierra=int((libre&(semilla>.037)).sum()))
 return tabla,info
def ajuste(lis,before):
 original=before[:,:,:3].astype(float)
 # Heredar en cada margen el tipo local de cubierta presente a poca distancia.
 med=ndi.gaussian_filter(original,(3.,3.,0.))
 goal=original.copy();peso=np.zeros(before.shape[:2],'B')
 borde=peso.copy();centro=peso.copy()
 for y,x,k,borrar,aportar,dist,interior,usar,via,signo in lis:
  if not usar:
   if via>2.34:borde[y,x]=1
   continue
  orig=original[y,x]
  if borrar>.01:
   goal[y,x]=orig*(1.-borrar);peso[y,x]=max(1,round(borrar*15.))
   if interior or dist<.82:peso[y,x]=15;centro[y,x]=1
  elif aportar>.037 and orig.sum()<188:
   patron=med[y,x].copy()
   if patron.sum()<12.:
    patron=np.array([.78,.22,.0]) if signo>0 else np.array([.19,.81,.0])
   pat=patron/max(.0001,patron.sum())
   base=orig.sum()
   goal[y,x]=orig+pat*max(0.,245.-base)*aportar
   peso[y,x]=max(2,round(aportar*12))
  elif via>2.34:borde[y,x]=1
 ring=(peso>6).reshape(96,4,96,4).any((1,3)).repeat(4,0).repeat(4,1)&(borde>0)
 peso[ring]=6
 # Dos bloques comparten en 4x4 metros césped, hojarasca y el nuevo hilo de agua.
 # La paleta nativa es lineal. Conservar la proporción agregada de los dos
 # tipos de sotobosque y liberar el agua en su posición actual.
 if any(k=='S13d'for y,x,k,*_ in lis):
  for x0,y0 in ((3732,2199),(3763,2236)):
   v=x0%384//4*4;u=(12287-y0)%384//4*4;sl=np.s_[u:u+4,v:v+4]
   assert np.all(peso[sl]>0)and np.max(original[sl][:,:,2])==0 and np.all(original[sl].sum(2)==255)
   previo=goal[sl].copy();tinte=previo.sum((0,1))
   goal[sl]=previo.sum(2)[:,:,None]*(tinte/tinte.sum())
   ring[sl]=False;peso[sl]=15
 return goal,peso,ring,centro>0
def operar(lis,buf,tipo):
 before=tx.decode(buf,tipo);u=before[:,:,:3].astype(float)
 goal,peso,ring,fondo=ajuste(lis,before)
 def encode(peso,goal):
  return textura.empaquetar(buf.tobytes(),tipo,before,np.uint8(np.rint(goal)),peso)[:2]
 raw,post=encode(peso,goal)
 # Los colores de un DXT5 sólo tienen cuatro valores alineados. Mantener el tono original
 # del anillo si hay que forzar la paleta. En el centro vale más agua libre que hierba en el borde.
 problema=np.max(abs(u-post[:,:,:3]),2)*ring>48
 alto=problema.reshape(96,4,96,4).any((1,3)).repeat(4,0).repeat(4,1)
 if alto.any():
  peso[alto&ring]=0;raw,post=encode(peso,goal)
 # Si la paleta DXT5 arrastra un tono nuevo al cauce que ya estaba limpio,
 # preservar el bloque exacto. No se suprime vegetación ni se introduce un tercer pigmento.
 if any(k=='Pliussa' for y,x,k,*_ in lis):
  alto=fondo&(post[:,:,:3].sum(2)>45)
  for y,x in zip(*np.where(alto)):
   sl=np.s_[y//4*4:y//4*4+4,x//4*4:x//4*4+4]
   assert np.max(u[sl].sum(2)[fondo[sl]])<=45
   peso[sl]=0
  if alto.any():raw,post=encode(peso,goal)
 assert np.max(abs(u-post[:,:,:3])[ring],initial=0)<=48.
 return raw,post,before,peso,ring,fondo
def aplicar(src,root,prueba=False,alto=False):
 areas=read(src/'areas.json')
 d,ctl=parches(alto)
 if prueba:print('datos',ctl,flush=True)
 if not prueba:
  root.mkdir(exist_ok=True)
  for nom,pin in areas['sha'].items():
   ext=src/nom;fu=root/nom
   assert ext.name==nom and nom.endswith('.dxt')and sha(ext)==pin
   if nom[0]=='s':
    if not fu.exists():os.link(ext,fu)
    assert ext.samefile(fu)
   else:
    assert not fu.exists()or not fu.samefile(ext)
    shutil.copyfile(ext,fu)
  prev={tuple(q['p']):q['stats'] for q in map(json.loads,(src/'progreso.ndjson').read_text(encoding="utf-8").splitlines())}
 files={l:np.memmap(root/('m'+str(l)+'.dxt'),dtype='B',mode='r'if prueba else 'r+',shape=(3072>>l,3072>>l,16))for l in ([0]if prueba else tx.levels)}
 matriz=defaultdict(list);stats=Counter()
 for (i,j),lis in sorted(d.items()):
  tipo=0xff05
  if not prueba:
   tipo,ori=tx.cortar(i,j,'m');assert tipo==0xff05
  for l in files:
   n=96>>l;buf=files[l][j*n:(j+1)*n,i*n:(i+1)*n]
   if not l:
    raw,post,before,peso,ring,centro=operar(lis,buf,tipo)
    dif=post[:,:,:3].astype(np.int16)-before[:,:,:3].astype(np.int16)
    for y,x,k,borrar,aportar,dist,interior,usar,via,signo in lis:
     matriz[k].append([borrar,aportar,dist,interior,via,int(before[y,x,:3].sum()),int(post[y,x,:3].sum()),int(ring[y,x]),int(centro[y,x]),x+i*384+.5,12288-j*384-y-.5])
    if prueba:continue
    puntos=int(np.any(dif,2).sum())
    prev[i,j]['pliussa_m2'if alto else 'bordes_m2']=puntos
   else:
    before=tx.decode(buf,tipo);q=1<<l;r=384//q;delta=dif.reshape(r,q,r,q,3).sum((1,3),dtype='i')/(q*q)
    goal=np.uint8(np.rint(np.clip(before[:,:,:3]+delta,0,255)))
    peso=peso.reshape(r,2,r,2).max((1,3))
    peso=np.where((abs(delta).max(2)>=1.94),peso,0).astype('B')
    raw,post,mod=textura.empaquetar(buf.tobytes(),tipo,before,goal,peso)
   buf[:]=np.frombuffer(raw,dtype='B').reshape(buf.shape)
   if not l:
    prev[i,j]['m']=int(np.any(post!=tx.decode(ori[0],tipo),2).sum());prev[i,j]['m_bloques']=int(np.any(buf!=ori[l],2).sum())
    print('zona',i,j,puntos,flush=True)
 for k,ar in matriz.items():
  g=np.array(ar);donde=g[:,8]>0
  a=g[donde];crit=g[g[:,2]<.76]
  off=crit[crit[:,6]>50]
  ctl[k].update(alta_antes=np.sum(a[:,5]>45),alta_despues=np.sum(a[:,6]>45),eje_antes=np.sum(crit[:,5]>45),eje_despues=np.sum(crit[:,6]>45),integracion=np.sum((g[:,1]>.05)&(g[:,6]-g[:,5]>16)),radio=np.max(g[g[:,5]!=g[:,6],2]))
  print(k,ctl[k],off[:4].round(1).tolist(),flush=True)
  if not prueba:
   assert ctl[k]['radio']<9.34 and ctl[k]['eje_despues']==0 and ctl[k]['alta_despues']==0
 if prueba:return
 for q in files.values():q.flush()
 for v in prev.values():stats.update(v)
 put(root/'progreso.ndjson',(''.join(json.dumps(dict(p=k,stats=v))+'\n'for k,v in prev.items())).encode('utf-8'))
 srcf=read(src/'fuentes.json')
 srcf['fuentes'][Path(__file__).name]=sha(Path(__file__))
 if alto:ctl={**srcf['sotobosque'],**ctl}
 srcf.update(sotobosque=ctl,frontera_4m=[[3732,2199],[3763,2236]],antes_cauce=sha(src/'areas.json'))
 save(root/'fuentes.json',srcf)
 save(root/'areas.json',dict(areas=stats,sha={p.name:sha(p)for p in root.glob('*.dxt')}))
 print('área',stats['bordes_m2'],len(matriz),flush=True)
if __name__=='__main__':
 assert textura.sha(real/'tex.dll')==read(real/'piel7/fuentes.json')['compilado']=='7f1a1c7d9f32078acfc84f4852f09ad7068fd95000606f6674ab142bc3301ed3'
 textura.D=real
 if len(sys.argv)>1 and sys.argv[1]=='alto':
  assert espejo and (D/'p_alto/Pliussa-fuente.npz').is_file()
  src=real/'piel9';salida=real/'optima3'
  if len(sys.argv)==2:aplicar(real/'piel8',real/'piel8',True,True)
  else:
   sup.cargar()
   if not(src/'areas.json').exists():aplicar(real/'piel8',src,alto=True)
   if not(src/'piezas.json').exists():sup.revestir(src)
   if not(salida/'piezas.json').exists():empacar(src,salida)
   if not(salida/'texturas.json').exists():sup.comparar(salida)
 elif len(sys.argv)==1:aplicar(real/'piel7',D/'piel7',True)
 else:
  src=real/sys.argv[1];salida=real/sys.argv[2];sup.cargar()
  if not(src/'areas.json').exists():aplicar(real/'piel7',src)
  if not(src/'piezas.json').exists():sup.revestir(src)
  if not(salida/'piezas.json').exists():empacar(src,salida)
  if not(salida/'texturas.json').exists():sup.comparar(salida)
