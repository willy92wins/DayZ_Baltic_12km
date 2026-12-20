from revestir import *
import tejido as tx,revestir as revest
def cargar():
 # Una lectura secuencial de capas, sin búsquedas aleatorias en disco.
 f,hd,t,meta=tabla()
 data=f.read_bytes();assert code(data)==A['archivos'][f.name]
 def fuente(nombre):
  assert nombre.startswith(world+'/data/layers/')
  u=t[nombre[len(world)+1:]]
  return data[u.offset:u.offset+u.size]
 tx.recurso=revest.recurso=fuente
def surcos():
 # Dos huellas distintas. El eje permanece pisado pero la transición depende de su uso y del suelo.
 e=np.zeros((12288,12288),'B');fer=np.zeros_like(e)
 def marcar(p,ancho,faja,material,vel=1.,suavizar=False):
  g=equi(np.array(p),.39);s=cum(g)
  marca=.39*np.sin(g[:,0]*.63+.24*g[:,1])+.35*np.sin(g[:,1]*1.17-.52*g[:,0])+.26*np.sin(g[:,1]*.221+g[:,0]*.301)
  radio=ancho*(1.+(.108 if material is e else .033)*marca)
  dif=1.
  if suavizar:dif=.12+.88*fundir(s,.1,5.75)
  n=int(np.ceil(ancho*1.11+faja));x,z=g.T
  xi,zi=np.floor(g.T).astype(int)
  for d1 in range(-n,n+1):
   for d2 in range(-n,n+1):
    a=xi+d1;b=zi+d2
    fuerza=np.uint8(np.rint(255*vel*dif*(1.-fundir(np.hypot(x-a-.5,z-b-.5),radio,radio+faja))))
    q=(fuerza>0)&(a>=0)&(b>=0)&(a<12288)&(b<12288)
    np.maximum.at(material,(12287-b[q],a[q]),fuerza[q])
 datos={v['id']:v for v in read(D/'definitivas.json')}
 for k,p in caminos().items():
  tipo=datos.get(k,{}).get('tipo','paso')
  ancho={'desvio':1.26,'senda':.92,'reserva':.84,'monte':.86,'costa':.88,'tablado':1.10,'arcén':1.07,'paso':1.16}[tipo]
  suave=(tipo in ('costa','reserva','monte','senda')and not k.startswith(('S13','S14','S15','S16')))or k in ['S13c','S16c','S16b','S16a']
  marcar(p,ancho,.83,e,suavizar=suave)
 for p in rail.values():marcar(p['p'],2.17,.77,fer)
 for a in stops:
  u=rail[a['line']];sl=slice(a['start'],a['end']+1)
  p=u['p'][sl]+u['n'][sl]*a['side']*3.84
  f=(p[-1]-p[0])/leng(p[-1]-p[0]);marcar(np.vstack([p[0]-f,p,p[-1]+f]),1.68,.7,fer)
 for v in read(D/'embarque2/obra.json')['objetos'].values():
  a,b=np.array([v['inicio'],v['fin']]);f=(b-a)/leng(b-a)
  marcar([a-f*.68,b+f*1.18],v['ancho']*.5+.67,.71,fer)
 for k in ('S13d','S14b'):
  b=read(D/'pasosSur.json')[k];f=np.array(b['tangente']);a=np.array(b['eje'][0])
  for x in (a,a+b['largo']*f):marcar([x-f*2.35,x+f*2.35],1.70,.57,fer)
 return e,fer
def renovar(src,root,base):
 assert not (root/'piel.zip').exists()
 marca,metal=surcos()
 proteccion=nichos()['proteccion']
 gc=vigente();hh=np.load(C/'hu.npy')
 assert base.is_dir()
 root.mkdir(exist_ok=True)
 srcf=read(src/'fuentes.json')
 assert srcf['datos']['terreno']==sha(C/'hu.npy')
 for file,huella in read(src/'areas.json')['sha'].items():
  assert file.endswith('.dxt')and file==Path(file).name
  assert sha(src/file)==huella
  if file[0]=='s':
   if not (root/file).exists():os.link(src/file,root/file)
   assert sha(root/file)==huella
  else:
   if (root/file).exists():assert not (root/file).samefile(src/file)
   shutil.copyfile(src/file,root/file)
 print('núcleos',int((marca>252).sum()),int((metal>252).sum()),flush=True)
 prev={tuple(q['p']):q['stats'] for q in map(json.loads,(src/'progreso.ndjson').read_text(encoding="utf-8").splitlines())}
 assert len(prev)==1024
 files={l:np.memmap(root/('m'+str(l)+'.dxt'),dtype='B',mode='r+',shape=(3072>>l,3072>>l,16))for l in levels}
 cnt=Counter();episodios=Counter();ta=time.monotonic()
 for j in range(32):
  for i in range(32):
   def sub(z):return np.s_[j*z:(j+1)*z,i*z:(i+1)*z]
   a=marca[sub(384)];v=metal[sub(384)]
   apl=np.maximum(a,v)
   if not apl.any():continue
   xo,zo=np.where(apl>0);x=i*384+zo+.5;z=12288-j*384-xo-.5
   cell=celda(x,z);gg=grid(x,z);wet=gc['agua'][gg]|gc['orillas'][gg]|(suelo(np.stack([x,z],1),hh)<.957)
   fijo=wet|hum[cell]|rv[cell]|(proteccion[cell]<=5.)
   # Eliminar hierba generada bajo rampas y vías sobre tierra. Bajo puentes, río, reservas y humedales intactos.
   apl[xo[fijo],zo[fijo]]=0
   if not apl.any():continue
   tipo,ori=cortar(i,j,'m');assert tipo==0xff05
   s=prev[i,j]
   for l in levels:
    buf=files[l][sub(96>>l)]
    before=decode(buf,tipo)
    if not l:
     orig=decode(ori[0],tipo)
     goal=np.uint8(np.rint(before[:,:,:3]*(1.-apl[:,:,None].astype('f')/255.)))
     # Un bloque de color contiene 16 píxeles. Dar prioridad al eje sin desplazar vegetación en celdas reservadas.
     toca=(apl>0).reshape(96,4,96,4).any((1,3))
     peso=toca.repeat(4,0).repeat(4,1).astype('B')
     ix,iz=np.where(peso)
     x=i*384+iz+.5;z=12288-j*384-ix-.5
     cell=celda(x,z);gg=grid(x,z)
     fijo=gc['agua'][gg]|gc['orillas'][gg]|hum[cell]|rv[cell]|(proteccion[cell]<=5.)|(suelo(np.stack([x,z],1),hh)<.957)
     peso[ix[fijo],iz[fijo]]=0
     peso+=np.uint8(np.rint(apl/18.5))
     assert peso.max()<=15 and not peso[ix[fijo],iz[fijo]].any()
    else:
     q=1<<l;r=384//q;delta=dif0.reshape(r,q,r,q,3).sum((1,3),dtype='i')/(q*q)
     goal=np.uint8(np.rint(np.clip(before[:,:,:3]+delta,0,255)))
     peso=peso.reshape(r,2,r,2).max((1,3))
     peso=np.where((abs(delta).max(2)>=1.94),peso,0).astype('B')
    salida,post,cambios=empaquetar(buf.tobytes(),tipo,before,goal,peso)
    buf[:]=np.frombuffer(salida,dtype='B').reshape(buf.shape)
    if not l:
     dif0=post[:,:,:3].astype(np.int16)-before[:,:,:3]
     s['m']=int(np.any(post!=orig,2).sum());s['m_bloques']=int(np.any(buf!=ori[l],2).sum())
     s['repaso']=int(np.any(dif0,2).sum());s['pisada']=int((apl>=223).sum())
     for pre,mat0 in [('senda',a),('tren',v)]:
      m=(mat0>=253)&(apl>=253);n=before[m,:3].sum(1);y=post[m,:3].sum(1)
      episodios[pre]+=len(n);episodios[pre+'_antes']+=int((n>=45).sum());episodios[pre+'_despues']+=int((y>=45).sum())
  if not (j+1)%8:print('acabado',j+1,round(time.monotonic()-ta,1),episodios,flush=True)
 for q in files.values():q.flush()
 for v in prev.values():cnt.update(v)
 put(root/'progreso.ndjson',(''.join(json.dumps(dict(p=k,stats=v))+'\n' for k,v in prev.items())).encode('utf-8'))
 srcf['fuentes'][Path(__file__).name]=sha(Path(__file__))
 srcf.update(gestion='Refuerzo de los ejes y despeje de hierba procedural en las llegadas y la vía',anterior=sha(src/'areas.json'),control_ejes=episodios)
 save(root/'fuentes.json',srcf)
 save(root/'areas.json',dict(areas=cnt,sha={p.name:sha(p)for p in root.glob('*.dxt')}))
 print('área',cnt,flush=True)
if __name__=='__main__':
 root=D/sys.argv[2];cargar()
 if not (root/'areas.json').exists():renovar(D/sys.argv[1],root,D/sys.argv[3])
 if not (root/'piezas.json').exists():revestir(root)
 comparar(root)
