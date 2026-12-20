from biomas import *
def preparar(base,tag,salida):
 t=np.load(C/(tag+'.npy'));src=D/read(base/'ribera.json')['carpeta']
 perfiles=read(D/'rutaA1.json')
 lugares=read(D/'rutaA1-sitios.json')
 with np.load(src/'salida.npz')as f:bed=Plano(f['gravaV']);agua1=Plano(f['vista'])
 with np.load(src/'arena.npz')as f:wet=cKDTree(f['p'])
 p=xz.copy()
 with np.load(base/'vegetacion.npz')as f:
  ix=f['planta'][f['traslado']];d=f['nuevo'][f['traslado']].astype(float)-f['antes'][f['traslado']].astype(float)
  p[ix]+=d[:,::2]
 ij=np.flatnonzero(leng(p-[4800,5376])<55.);vecinos=cKDTree(p[ij])
 rad=catarr('radioV')[mi[ij]]*np.linalg.norm(ob['matrix'][sel[ij],:3],axis=1);rad=np.clip(rad,.35,2.4)
 for f in perfiles:
  for pt in [f['feet']]+f['alts']:
   q=np.array(pt)[[0,2]][None]
   yy=float(suelo(q,t)[0]);assert abs(yy-pt[1])<.016,(f['id'],pt,yy)
   pt[1]=round(yy,6)
 def hacer(tit,nota,pos,dst,altura=0.16):
  origin=np.array(pos);fin=np.array(dst)
  objetivo=agua1.top(fin[None],.75)[0]+altura
  dx=np.arange(-3.,3.01,.26)
  q=origin+np.stack(np.meshgrid(dx,dx),-1).reshape(-1,2)
  suelo0=suelo(q,t)
  dist=leng(q-fin)
  probe=grid(*q.T)
  libre=(dist>7.5)&(dist<15.2)&(suelo0>1.17)&(suelo0-agua1.top(q,.85)>.18)&(bed.top(q)<suelo0-.07)&(wet.query(q)[0]>2.0)
  libre&=~vigente()['agua'][probe]&~vigente()['orillas'][probe]&~mascara2()['vial'][probe]
  a,k=vecinos.query(q,k=9)
  libre&=(a-rad[k]).min(1)>.91
  pitch=np.degrees(np.arctan2(objetivo-suelo0-1.6,dist))
  ix=np.flatnonzero(libre&(pitch>-24)&(pitch<-4))
  assert len(ix)>5,(tit,len(ix))
  tt=np.linspace(.0,.94,20)
  p=q[ix,None]+(fin-q[ix,None])*tt[None,:,None]
  d,j=vecinos.query(p.reshape(-1,2),k=7)
  libres=np.min(d-rad[j],1).reshape(len(ix),-1)
  top=np.maximum(suelo(p.reshape(-1,2),t),bed.top(p.reshape(-1,2))).reshape(len(ix),-1)
  tapa=(suelo0[ix,None]+1.60)*(1.-tt)+objetivo*tt-top
  peso=leng(q[ix]-origin)*.41+.082*abs(pitch[ix]+12.5)+np.maximum(.52-libres,0).sum(1)*1.0+np.sum(tapa<.065,1)*2.1
  i=ix[np.argmin(peso)]
  assert libres[np.argmin(peso)].min()>-.27
  def punto(k):return np.array([q[k,0],suelo0[k],q[k,1]]).round(6).tolist()
  others=[]
  for j in ix[np.argsort(peso)]:
   if not .40<leng(q[i]-q[j])<1.6 or abs(suelo0[i]-suelo0[j])>.185:continue
   if all(leng(q[j]-q[a])>.4 for a in others):others.append(j)
   if len(others)==4:break
  iid='V%02d'%(len(perfiles)+1)
  perfiles.append(dict(id=iid,feet=punto(i),target=[fin[0],round(objetivo,6),fin[1]],alts=[punto(j)for j in others]))
  lugares.append(dict(id=iid,titulo=tit,subtitulo=nota,sector=sector(*q[i])+1,tipo='ribera',lugar=dst,frente=wet.query(q[i])[0],coste=peso.min()))
  print(iid,punto(i),fin,round(pitch[i],1),len(others),libres[np.argmin(peso)].min(),flush=True)
 hacer('Saba bajo','Paso de la lámina alta al rápido y llegada a la curva.',[4786.89,5376.42],[4796.2,5381.2],.22)
 hacer('Remanso del Saba','Vuelta del brazo corto al cauce, desde la margen de la carretera.',[4796.52,5361.7],[4807.47,5364.32],.20)
 assert len(perfiles)==len(lugares)==22 and {s['sector']for s in lugares}==set(range(1,17))
 save(D/(salida+'.json'),perfiles);save(D/(salida+'-sitios.json'),lugares)
if __name__=='__main__':preparar(D/sys.argv[1],sys.argv[2],sys.argv[3])
