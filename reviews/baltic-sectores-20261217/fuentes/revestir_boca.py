from revestir import *
import tejido as tx
def renovar(base,root,tag):
 root.mkdir(exist_ok=True)
 src=D/'piel1';data=read(base/'ribera.json');obra=D/data['carpeta']
 out=read(src/'areas.json')
 for file,huella in out['sha'].items():
  assert file.endswith('.dxt')and file==Path(file).name
  assert sha(src/file)==huella
  if not (root/file).exists():shutil.copyfile(src/file,root/file)
  assert not (root/file).samefile(src/file)
 srcf=read(src/'fuentes.json')
 assert all(sha(R/'fuentes'/n)==v for n,v in srcf['fuentes'].items())
 env,tf,ts,hh=ambiente()
 new=np.load(C/(tag+'.npy'));assert code(new.tobytes())==next(iter(data['modelo']['objetos'].values()))['relieve']
 iy,ix=np.where(hh!=new);tiles=set()
 for dx in [-67.,67.]:
  for dz in [-67.,67.]:tiles.update(zip(((ix*6+dx)//384).astype(int).tolist(),((iy*6+6+dz)//384).astype(int).tolist()))
 assert (12,17)in tiles and (12,18)in tiles
 anterior=read(D/'nueve_final.json')
 prev={v['ix']:v['pos'] for v in anterior}
 for key,campo_m in [('frondosa','frondosa'),('conifera','conifera'),('matorral','matorral')]:
  c=np.zeros(h.shape,dtype='f')
  for v in data['cambios']:
   if v['tipo']!=key:continue
   p=np.array(prev[v['ix']]) if v['ix']in prev else xz[v['ix']]
   c[celda(*p)]-=1.;c[celda(*np.array(v['pos']))]+=1.
  env[campo_m]+=ndi.gaussian_filter(c,1.72)
 env['arboles']=env['conifera']+env['frondosa']
 env['pend']=np.hypot(*np.gradient(new,6.));hh[:]=new
 with np.load(obra/'salida.npz')as u:bed=Plano(u['gravaV']);wat=Plano(u['vista'])
 with np.load(obra/'arena.npz')as u:wet=cKDTree(u['p'])
 def capa_final(i,j,M0,S0):
  a,b,w,q=pintar(i,j,M0,S0)
  if (i,j)not in [(12,17),(12,18)]:return a,b,w,q
  x,z=np.meshgrid(i*384+np.arange(384)+.5,12288-j*384-np.arange(384)-.5)
  dentro=(x<4825)&(z>5352)&(x>4781)&(z<5403)
  p=np.stack([x[dentro],z[dentro]],1)
  g=celda(*p.T);d=wet.query(p)[0]
  original=suelo(p,new)
  agua=wat.top(p,.79);alto=np.maximum(original,bed.top(p))
  barra=np.minimum(alto-agua,d*.38)
  # Sustituir únicamente el cambio en el cauce y la grava del remanso, nunca la carretera ni la brizna de otro bajo.
  seco=(1.-fundir(d,.42,2.95))*(1.-fundir(barra,.02,.43))
  largo=fundir(p[:,1],5352.,5357.)*(1-fundir(p[:,1],5396.,5403.))*fundir(p[:,0],4781.,4784.)*(1-fundir(p[:,0],4821.,4825.))
  hume=np.maximum(seco,(alto-agua<.03).astype(float))
  alfa=largo*hume
  assert not np.any((alfa>.001)&(campo['apoyos'][g]|campo['navegable'][g]|hum[g]|rv[g]|campo['firme'][g]|(vial[g]<5.)))
  alfa=np.where(alfa>.038,alfa,0.)
  alpha=alfa[:,None]
  color=(.5+.25*np.sin(.92*p[:,0]+.69*p[:,1])+.25*np.cos(.42*p[:,0]-1.32*p[:,1]))
  grav=np.array([56.,47.,34.])+np.clip((barra+.29)/.37,0.,1.)[:,None]*[24.,24.,21.]+color[:,None]*[5.,4.,3.]
  a[dentro]=np.uint8(np.rint(a[dentro]*(1.-alpha)))
  b[dentro]=np.uint8(np.rint((1-alpha)*b[dentro]+alpha*grav))
  w[dentro]=np.maximum(w[dentro],np.uint8(np.ceil(alfa*5.)))
  q['saba']=int((alfa>.038).sum());return a,b,w,q
 tx.pintar=capa_final
 lista={tuple(v['p']):v['stats'] for v in map(json.loads,(src/'progreso.ndjson').read_text(encoding="utf-8").splitlines())}
 assert len(lista)==32*32 and all(u in lista for u in tiles)
 files=contener(root,'r+')
 for i,j in sorted(tiles):
  _,buf,stats=baldosa((i,j))
  lista[i,j]=stats
  print('tesela',i,j,'Saba',stats.get('saba',0),flush=True)
  for (k,l),m in files.items():
   z=96>>l;part=m[j*z:(j+1)*z,i*z:(i+1)*z];part[:]=buf[k][l]
 for m in files.values():m.flush()
 areas=Counter()
 for u in lista.values():areas.update(u)
 assert areas['saba']>400
 put(root/'progreso.ndjson',(''.join(json.dumps(dict(p=k,stats=v))+'\n' for k,v in lista.items())).encode('utf-8'))
 srcf['fuentes']['revestir_boca.py']=sha(Path(__file__))
 srcf['datos'].update(terreno=sha(C/(tag+'.npy')),arbolado=sha(base/'vegetacion.npz'),saba=sha(base/'ribera.json'))
 srcf.update(gestion='Piel de partida verificada y recalculada en las teselas indicadas',partida=sha(src/'areas.json'),teselas=sorted(tiles))
 save(root/'fuentes.json',srcf)
 save(root/'areas.json',dict(areas=areas,sha={p.name:sha(p)for p in root.glob('*.dxt')}))
 print('área',areas,flush=True)
if __name__=='__main__':renovar(D/sys.argv[1],D/sys.argv[2],sys.argv[3])
