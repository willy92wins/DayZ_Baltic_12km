from emplazar import *
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.ndimage import gaussian_filter1d
class Accesos:
 def __init__(self,root,tag):
  self.t=np.load(C/(tag+'.npy'));assert code(self.t.tobytes())==read(root/'wrp.json')['alturas']
  self.cruces=read(D/'ramales.json')['cruces']
  self.pasos=[np.array(s['p'])for s in read(D/'pasos.json')if s['tratamiento']=='paso peatonal']
  self.piedra=np.array(self.pasos+[np.asarray(j['centro'])for j in self.cruces.values()])
  self.reserva=rv|hum|campo['navegable']|campo['apoyos']
  self.agua=vigente()['agua']|vigente()['orillas']
  with np.load(D/read(root/'ribera.json')['carpeta']/'arena.npz')as f:self.agua[grid(*f['p'].T)]=True
  self.via=mascara2()['tren'].copy()
  self.caminos=caminos()
  t=Image.new('L',(6144,6144));d=ImageDraw.Draw(t)
  for g in self.caminos.values():d.line(convertir(g),2,width=2)
  for q in read(root/'lineas.json')['pistas']:d.line(convertir(q),1,width=2)
  self.red=np.array(t)
  for p in self.piedra:
   i,j=grid(*p);z,x=np.mgrid[-5:6,-5:6]
   if i<6 or j<6 or i>6137 or j>6137:continue
   cruz=(z*z+x*x<=24)&(self.red[i-5:i+6,j-5:j+6]>0)
   self.via[i-5:i+6,j-5:j+6]&=~cruz
  a=xz.astype(float)
  with np.load(root/'vegetacion.npz')as u:
   ix=u['planta'][u['traslado']];a[ix]+=(u['nuevo'][u['traslado']].astype(float)-u['antes'][u['traslado']])[:,::2]
  self.a=a;self.troncos=(tipos=='conifera')|(tipos=='frondosa')|(tipos=='tronco')
  self.pies=np.zeros_like(self.red);np.add.at(self.pies,grid(*a.T),np.where(self.troncos,5,1).astype('B'))
  self.arbol=cKDTree(a)
  # Seleccionar sólo los cantos reales de calzada con rasante cercana al terreno.
  v=fisico();q=v.reshape(-1,3)
  pares=np.vstack([v[:,[j,(j+1)%3]]for j in range(3)])
  c=np.rint(pares[:,:,[0,2]]*25).astype(np.int64)
  m=c[:,:,0]*1000000+c[:,:,1];m.sort(axis=1)
  _,ix,cnt=np.unique(m,axis=0,return_index=True,return_counts=True)
  edges=pares[ix[cnt==1]];lon=leng(edges[:,0,::2]-edges[:,1,::2])
  e=edges[lon>.76]
  borde=np.vstack([e[:,0]*r+e[:,1]*(1-r)for r in [.1,.4,.7]])
  q=borde[:,::2];a,b=celda(*q.T);g=grid(*q.T)
  margen=borde[:,1]-suelo(q,self.t)
  ok=(margen>=-.015)&(margen<=.171)&~self.agua[g]&~self.via[g]&~self.reserva[a,b]&(pend[a,b]<.19)
  self.canto=cKDTree(q[ok]);self.resalto=margen[ok]
  print('puntos',len(q),int(ok.sum()),flush=True)
 def salida(self,p0,amp):
  x,z=grid(*p0);i0=max(1,x-amp//2);j0=max(1,z-amp//2)
  rows=np.s_[i0:min(6143,x+amp//2+1),j0:min(6143,z+amp//2+1)]
  ind=self.canto.query_ball_point(p0,amp-7.)
  if not ind:return None
  ids=np.asarray(ind);q=self.canto.data[ids];a,b=grid(*q.T)
  anchos=self.red[rows];alto,ancho=anchos.shape
  coste=np.where(anchos>0,1.05,2.1).astype('f')
  coste+=ndi.gaussian_filter(self.pies[rows].astype('f'),.72)*2.8
  fl=ndi.maximum_filter(self.agua[rows],3)|self.via[rows]
  fl|=self.reserva[(np.arange(alto)[:,None]+i0+1)//3,(np.arange(ancho)[None,:]+j0+1)//3]
  # El punto de la carretera puede estar 1 m desplazado respecto al centro de la casilla.
  pasos=(a-i0)*ancho+b-j0
  tb=~fl.ravel()[pasos]
  if not tb.any():return None
  valid=np.flatnonzero(~fl);all0=np.arange(anchos.size)
  def pos(k):return np.stack([(j0+k%ancho)*2,N-(i0+k//ancho)*2],-1)
  h0=suelo(pos(all0),self.t)
  a0=[];b0=[];v0=[];coste=coste.ravel()
  for dx,dz in [(1,0),(0,1),(1,1),(1,-1)]:
   st=valid[(valid%ancho+dx<ancho)&(valid//ancho+dz>=0)&(valid//ancho+dz<alto)]
   k=dx+dz*ancho;L=2*np.hypot(dx,dz)
   active=~fl.ravel()[st+k]&(abs(h0[st+k]-h0[st])<.194*L)
   if dx and dz:active&=~fl.ravel()[st+dx]&~fl.ravel()[st+k-dx]
   st=st[active];end=st+k
   g=((h0[end]-h0[st])/L)**2
   pesos=(.5*(coste[st]+coste[end])+32.*g)*L
   a0.append(st.astype('i'));b0.append(end.astype('i'));v0.append(pesos.astype('f'))
  red=csr_matrix((np.hstack(v0),(np.hstack(a0),np.hstack(b0))),shape=(anchos.size,)*2)
  del v0,a0,b0
  ini=(x-i0)*ancho+z-j0
  if fl.ravel()[ini]:return None
  dist,ant=dijkstra(red,indices=int(ini),directed=False,return_predecessors=True)
  del red
  vs=dist[pasos]+self.resalto[ids]*40.
  vs[~tb]=np.inf;cands=np.argsort(vs)
  for n in cands[:20]:
   if not np.isfinite(vs[n]):break
   ix=pasos[n];a0=[ix]
   while ix!=ini:
    ix=ant[ix];assert ix>=0
    a0.append(ix)
   a0=np.array(a0[::-1]);p=pos(a0).astype(float);p[0]=p0
   if len(p)<2:continue
   p=np.vstack([p,q[n]])if leng(q[n]-p[-1])>.24 else np.vstack([p[:-1],q[n]])
   for sig in (2.,1.,.53,0.):
    raw=gaussian_filter1d(p,sig,axis=0,mode='nearest')if sig else p.copy()
    raw[0]=p0;raw[-1]=q[n]
    # Se conserva como propuesta. No escribir carreteras ni mover árboles en esta etapa.
    r=np.array(sh.simplify(sh.LineString(raw),.28).coords).round(2)
    s=equi(r,.35);g=grid(*s.T);c=celda(*s.T)
    if np.any(self.via[g]|self.agua[g]|self.reserva[c]):continue
    bajo=suelo(s,self.t)
    pendiente=np.max(abs(np.diff(bajo))/np.maximum(leng(np.diff(s,axis=0)),1.e-6))
    if pendiente>.24:continue
    a1,c1=self.arbol.query(s,k=5)
    cerca=np.unique(c1[a1<1.6]);suma=int(self.troncos[cerca].sum())
    puntos=self.piedra[cKDTree(s).query(self.piedra)[0]<3.2]
    return dict(p=r,metros=round(cum(r)[-1],1),inicio=r[-1],cota=round(bajo[-1]+self.resalto[ids[n]],3),borde_cm=round(self.resalto[ids[n]]*100,1),desnivel=round(max(bajo)-min(bajo),2),pendiente=round(pendiente*100,1),pies=suma,arbustos=len(cerca)-suma,pasos=puntos,por_camino=round(np.mean(self.red[g]>0)*100),coste=round(vs[n],2))
 def todas(self,lotes,root):
  r={}
  for v in lotes:
   if v['tipo'] not in ('Ciudad','Cabecera'):continue
   p=np.asarray(v['p'])
   cerca=self.canto.query(p)[0]
   for dist in [max(200,int(cerca*1.35+82)),max(768,int(cerca*1.91)),1270]:
    f=self.salida(p,dist)
    if f:
     print(v['nombre'],[f[k]for k in ('metros','pendiente','pies','por_camino')],len(f['pasos']),flush=True);break
   if not f:print('sin acceso seco al firme',v['nombre'],flush=True)
   r[v['id']]=f
  (root/'entradas2.json').write_bytes(enc(r))
if __name__=='__main__':
 root=D/sys.argv[1];co=Accesos(root,sys.argv[2]);co.todas(read(D/'lotes3.json'),root)
