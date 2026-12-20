from hierba import *
def pisadas():
 # En esta pasada se actúa sólo en las tablas y en las cabeceras contiguas. Los humedales permanecen sin ningún cambio de relieve.
 score=defaultdict(list);contador={}
 objetivo=[]
 for p,r in read(D/'embarque2/obra.json')['objetos'].items():
  if r['nombre']=='Moskovski':continue
  a,b=np.array([r['inicio'],r['fin']]);f=unit(b-a)
  objetivo.append((r['nombre'],a-.93*f,b+1.30*f,1.96,1.24,True))
  c=read(D/'testeros.json')['tapas'][p][0];assert not c['puente']
  org=np.array(c['pos'])[::2];d=unit(np.array(c['cantos'])[1,1,::2]-org);j=perp(d)
  if j@f<0:j=-j
  objetivo.append((r['nombre']+' tope',org-j*12.2,org+.37*j,2.44,2.,True))
 for k in ['S13d','S14b']:
  t=read(D/'pasosSur.json')[k];a=np.array(t['eje'][0]);j=np.array(t['tangente'])
  for l,center in enumerate([a,a+j*t['largo']]):
   f=j*(2*l-1)
   objetivo.append((k+str(l),center-f*.49,center+f*2.35,1.59,.88,False))
 for r in read(D/'pasosVia1/obra.json')['objetos'].values():
  v=r['traza'];a,b=np.array([d['p']for d in v['lados']])
  objetivo.append((r['paso'],a,b,1.67,.96,False))
 wet=vigente();h0=np.load(C/'hv.npy')
 for k,a,b,ancho,radio,station in objetivo:
  ini,fin=np.floor(np.minimum(a,b)-4.).astype(int),np.ceil(np.maximum(a,b)+4.).astype(int)
  q=np.stack(np.meshgrid(np.arange(ini[0],fin[0]),np.arange(ini[1],fin[1])),-1).reshape(-1,2)+.5
  g=grid(*q.T);c=celda(*q.T)
  f=unit(b-a);dt=q-a;s=dt@f
  normal=dt@perp(f)
  dist=np.hypot(normal,np.maximum(0.,np.maximum(-s,s-leng(b-a))))
  fuerza=1.-fundir(dist,ancho-.04,ancho+.70+.114*np.sin(.8*s+.57*normal))
  fijo=wet['agua'][g]|wet['orillas'][g]|rv[c]|campo['navegable'][c]|(suelo(q,h0)<1.07)
  if station:
   assert not fijo[fuerza>0].any()
   assert np.min(nichos()['agua'][c][fuerza>0])>30.
  else:
   fijo|=hum[c]if not k.startswith('E')else hum[c]&(dist>1.82)
  fuerza[fijo]=0.
  x,z=np.floor(q.T).astype(int);z=12287-z
  for x0,y0,j,m0,fu in zip(x,z,fuerza,dist<radio,~fijo):
   if j>0.:
    score[x0//384,y0//384].append((y0%384,x0%384,j,m0 and fu,k,station))
  contador[k]=dict(centro=[a,b],ancho_m=round(2*radio,2),activos=np.sum(fuerza>0),en_humedal_seco=np.sum((fuerza>0)&hum[c]),minimo_suelo=suelo(q[fuerza>0],h0).min(initial=99.),metro_agua=nichos()['agua'][c][fuerza>0].min(initial=999.))
 return score,contador
def limpiar(src,root):
 root.mkdir(exist_ok=True)
 d,ctl=pisadas()
 for file,hx in read(src/'areas.json')['sha'].items():
  p=src/file;f=root/file
  assert p.name==file and file.endswith('.dxt')and sha(p)==hx
  if file[0]=='s':
   if not f.exists():os.link(p,f)
   assert f.samefile(p)
  else:
   if f.exists():assert not p.samefile(f)
   shutil.copyfile(p,f)
 prev={tuple(q['p']):q['stats'] for q in map(json.loads,(src/'progreso.ndjson').read_text(encoding="utf-8").splitlines())}
 files={l:np.memmap(root/('m'+str(l)+'.dxt'),dtype='B',mode='r+',shape=(3072>>l,3072>>l,16))for l in levels}
 cnt=Counter();total=Counter();prov=defaultdict(list)
 for (i,j),lis in sorted(d.items()):
  f=np.zeros((384,384));stats=prev[i,j]
  for y,x,p,t,k,est in lis:
   f[y,x]=max(f[y,x],p)
  tipo,ori=cortar(i,j,'m');assert tipo==0xff05
  for l in levels:
   n=96>>l;buf=files[l][j*n:(j+1)*n,i*n:(i+1)*n]
   before=decode(buf,tipo)
   if not l:
    goal=np.uint8(np.rint(before[:,:,:3]*(1.-f[:,:,None])))
    peso=np.uint8(np.ceil(f*15))
    # Dentro de un bloque DXT de 4 m, permitir redondeo de paleta en el borde seco.
    anillo=(f>.8).reshape(96,4,96,4).any((1,3)).repeat(4,0).repeat(4,1)&(f==0.)
    mezcla=np.zeros_like(f,dtype=bool)
    for y,x,p,t,k,est in lis:
     if est or k.startswith('E'):mezcla[y,x]=True
    estacion=mezcla.reshape(96,4,96,4).any((1,3)).repeat(4,0).repeat(4,1)
    l1,l2=np.where(anillo);g1=i*384+l2+.5;g2=12288-j*384-l1-.5
    idx=celda(g1,g2);gg=grid(g1,g2)
    valido=(~rv[idx])&(~hum[idx]|estacion[l1,l2])&~campo['navegable'][idx]&~vigente()['agua'][gg]&~vigente()['orillas'][gg]&(suelo(np.stack([g1,g2],1),np.load(C/'hv.npy'))>1.07)
    peso[l1[valido],l2[valido]]=7
    if (i,j)==(15,28):
     # Extremo este de la pasarela corta. Tres colores no colineales (grava, prado y pinar) en un único
     # bloque DXT. Mezclar los dos vegetales en los 16 m² secos, respetando su peso conjunto.
     y0,x0=12288-1500-384*j,5916-384*i
     blk=np.s_[y0:y0+4,x0:x0+4]
     assert y0%4==0 and x0%4==0 and np.all(peso[blk]>0)
     assert np.all(before[blk][:,:,:3].sum(2)==255) and np.all(before[blk][:,:,2]==0)
     objetivo=goal[blk].astype(float)
     p0=objetivo[:,:,:2].sum(2)
     ratio=objetivo[:,:,0].sum()/max(p0.sum(),1.)
     goal[blk]=np.uint8(np.rint(p0[:,:,None]*[ratio,1-ratio,0]))
     peso[blk]=14;anillo[blk]=False;stats['cruce_prado_pinar_m2']=16
   else:
    q=1<<l;r=384//q;delta=dif0.reshape(r,q,r,q,3).sum((1,3),dtype='i')/(q*q)
    goal=np.uint8(np.rint(np.clip(before[:,:,:3]+delta,0,255)))
    peso=peso.reshape(r,2,r,2).max((1,3))
    peso=np.where((abs(delta).max(2)>=1.94),peso,0).astype('B')
   salida,post,cambios=empaquetar(buf.tobytes(),tipo,before,goal,peso)
   if not l:
    # Si el bloque compartido requeriría quitar hierba de un borde lejano, conservar su paleta inicial.
    resid=np.max(abs(before[:,:,:3].astype(int)-post[:,:,:3]),2)*anillo
    alto=(resid>56).reshape(96,4,96,4).any((1,3))
    sostener=alto.repeat(4,0).repeat(4,1)
    if np.any(sostener):
     pr=np.where(anillo&sostener,0,peso).astype('B')
     x0,x1,_=empaquetar(buf.tobytes(),tipo,before,goal,pr)
     xx=np.frombuffer(salida,dtype='B').copy().reshape(buf.shape)
     xx[alto]=np.frombuffer(x0,dtype='B').reshape(buf.shape)[alto]
     salida=xx.tobytes();post[sostener]=x1[sostener]
    assert np.max(abs(before[anillo,:3].astype(int)-post[anillo,:3]),initial=0)<=56
   buf[:]=np.frombuffer(salida,dtype='B').reshape(buf.shape)
   if not l:
    dif0=post[:,:,:3].astype(np.int16)-before[:,:,:3]
    orig=decode(ori[0],tipo)
    stats['m']=int(np.any(post!=orig,2).sum());stats['m_bloques']=int(np.any(buf!=ori[l],2).sum())
    stats['extremos']=int(np.any(dif0,2).sum())
    stats['paleta']=int(np.sum(np.any(dif0,2)&anillo))
    print('paleta',i,j,stats['paleta'],abs(dif0[anillo]).max(initial=0),flush=True)
    for y,x,p,t,k,est in lis:
     if t:prov[k].append([int(before[y,x,:3].sum()),int(post[y,x,:3].sum())])
 for q in files.values():q.flush()
 for k,a in prov.items():
  g=np.array(a);ctl[k].update(muestreados=len(g),antes=np.sum(g[:,0]>44),despues=np.sum(g[:,1]>44),maximo=int(g[:,1].max()))
  print(k,len(g),np.sum(g[:,0]>44),np.sum(g[:,1]>44),g.max(0),flush=True)
 assert all(p['despues']==0 for p in ctl.values())
 for v in prev.values():cnt.update(v)
 put(root/'progreso.ndjson',(''.join(json.dumps(dict(p=k,stats=v))+'\n'for k,v in prev.items())).encode('utf-8'))
 srcf=read(src/'fuentes.json')
 srcf['fuentes'][Path(__file__).name]=sha(Path(__file__))
 srcf.update(gestion_terminales=ctl,antes_terminales=sha(src/'areas.json'),terreno_verificado=sha(C/'hv.npy'))
 save(root/'fuentes.json',srcf)
 save(root/'areas.json',dict(areas=cnt,sha={p.name:sha(p)for p in root.glob('*.dxt')}))
 print('área',cnt['extremos'],len(d),flush=True)
if __name__=='__main__':
 root=D/sys.argv[1]
 cargar()
 if not(root/'areas.json').exists():limpiar(D/'piel3',root)
 if len(sys.argv)>2:
  if not (root/'piezas.json').exists():revestir(root)
  comparar(root)
