from contacto_lagos import *
from arcenes import cierres
from scipy.optimize import minimize
from scipy.sparse import csr_matrix
def trazar():
 # Conservar la cota ya medida de las llegadas y las sendas, incluso de las alternativas de implantación.
 lotes=read(D/'B1/reparto4.json');llegadas=read(D/'B1/llegadas3.json')
 lines=list(caminos().values())
 for a in lotes:
  for b in [a]+a['variantes']:
   lines.append([b['p']]*2 if b['clase']=='lancha'else b.get('tramo',[b['p'],b['enlace']]))
 lines.extend(u['p'] for u in llegadas.values())
 prev=pintar_mascara(lines,5)
 for a in read(D/'rutaB1.json'):
  if a['id']=='V20':continue
  i,j=celda(*np.array(a['feet'])[::2]);prev[i-1:i+2,j-1:j+2]=True
 for a in read(M/'fuentes/camaras.json').values():
  for k in ['feet','target']:
   if k not in a:continue
   i,j=celda(*np.array(a[k])[::2]);prev[max(0,i-6):i+7,max(0,j-6):j+7]=True
 return prev
def aptas(y,id0):
 # Se verifica el área de influencia completa de cada nodo, incluidos los brazos cercanos de vías antiguas.
 m=cierres()|campo['nucleo']|vigente()['respeto']
 mask=ndi.maximum_filter(m,3)|trazar()|(tren<14.)|(h<1.375)|(abs(y-h)>.946)
 mask[:3]=mask[-3:]=True;mask[:,:3]=mask[:,-3:]=True
 ids=id0[~mask.ravel()[id0]]
 pos=nodos(ids)
 dd=Plano(np.load(F/'firmes.npy')).dist(pos,9.1)
 wet=hidrografia().dist(pos,9.1)
 # Conservar además la marea alta y las caras efectivas del cauce sin proyectar exclusión al otro lado de un claro.
 dist=ndi.maximum_filter(vigente()['agua']|vigente()['orillas'],3)[::3,::3]
 acu=ndi.maximum_filter(dist,3).ravel()[ids]
 # Los polígonos de un lago se extienden también bajo la ladera. Tratar un nodo de ese margen sólo si
 # las nueve cotas de los triángulos vecinos superan toda lámina posible y siguen sin tocar una orilla.
 nivel=np.full(len(pos),1.01)
 hidro=hidrografia()
 ii,jj=hidro.tree.query(sh.points(pos),predicate="dwithin",distance=8.65)
 np.maximum.at(nivel,ii,np.max(hidro.t[jj,:,1],1))
 alto=ndi.minimum_filter(y,3).ravel()[ids]
 firme_seco=(alto>nivel+.31)&~ndi.maximum_filter(vigente()['respeto'],3).ravel()[ids]
 return ids[(dd>8.6)&(((wet>8.65)&~acu)|firme_seco)]
def limite(a,k,hi,propuesta):
 # Restricciones lineales exactas para los dos faldones y el eje. Evitar empujar la malla a través del firme.
 res=propuesta.copy()
 for j in range(26):
  gap=(k*res[a]).sum(1)-hi;bad=gap>3.e-7
  if not np.any(bad):break
  q=a[bad];b=k[bad]*(res[q]>2.e-8)
  inc=gap[bad,None]*b/np.maximum(np.sum(b*b,axis=1)[:,None],1.e-12)
  diff=np.zeros_like(res);np.maximum.at(diff,q,inc);res=np.maximum(res-diff,0.)
 return res
def hacer():
 y=np.load(C/'hu.npy');dest=D/'D1';dest.mkdir(exist_ok=True)
 with np.load(C/'campos.npz')as r:p=r['p'];mid=r['borde'];longitud=r['metros']
 v0=mid[:,1]-suelo(mid[:,::2],y);lim0=(v0>.172)&(v0<1.3)
 idd,b=tabla_nodo(mid[:,::2])
 reg=np.zeros_like(h,bool);reg.ravel()[idd[lim0]]=True
 ens=ndi.maximum_filter(reg,3);ids=aptas(y,np.flatnonzero(ens))
 print('nodos aptos',len(ids),flush=True)
 g=np.zeros(h.shape,dtype=int).ravel();g[ids]=np.arange(1,len(ids)+1)
 def tabla0(z):return g[z]
 j=tabla0(idd);valid=np.any(j>0,1)&(v0<1.45)
 u=mid[valid];a0=v0[valid];xx,zz=u[:,::2].T
 target=.098+.014*np.sin(.32*xx-.137*zz)+.013*np.sin(.15*xx+.378*zz)
 vv=a0-target
 peso=np.clip(longitud[valid],.8,5.)
 t0=read(D/'rutaB1.json')[19];v20=np.array(t0['feet'])[::2]
 peso*=np.where(leng(u[:,::2]-v20)<44.,3.2,1.)
 def matriz(ind,w):
  ix=np.repeat(np.arange(len(ind)),ind.shape[1])
  m=csr_matrix((w.ravel(),(ix,ind.ravel())),shape=(len(ind),len(ids)+1))[:,1:]
  m.eliminate_zeros();return m
 E0=matriz(j[valid],b[valid])
 nd0,d=tabla_nodo(p[:,::2]);prev=p[:,1]-suelo(p[:,::2],y);l0=np.maximum(0.,prev-.0711)
 s=tabla0(nd0);g0=(s>0).any(1)&(l0<.61)
 am=s[g0];kt=d[g0];hi=l0[g0]
 ab=matriz(am,kt)
 # Restricción de curvatura de la transición, sin rectificar el trazado horizontal ni alisar la vegetación.
 eje=ids[:,None]+np.array([0,1,-1,2048,-2048])
 zeta=matriz(tabla0(eje),np.broadcast_to([1.,-.25,-.25,-.25,-.25],eje.shape))
 st=y.ravel()[ids]-y.ravel()[eje[:,1:]].mean(1)
 zetaT=zeta.T;E0T=E0.T;abT=ab.T
 maximo=np.minimum(.473,1.-(y-h).ravel()[ids])
 assert min(maximo)>0
 spans=(1.+.5*np.minimum(1.,vial.ravel()[ids]/14.))
 def costo(x):
  d=E0@x-vv;du=zeta@x;f=du+.36*st
  viol=np.maximum(0.,ab@x-hi);cal=peso*np.where(d<0.,1.,.165)
  return d@(cal*d)+.173*x@x+1.38*(f*spans)@f+14.*viol@viol,2*(E0T@(cal*d)+.173*x+zetaT@(1.38*spans*f)+abT@(14.*viol))
 res=minimize(costo,np.zeros(len(ids)),jac=True,method='L-BFGS-B',bounds=list(zip(np.zeros(len(ids)),maximo)),options=dict(maxiter=410,ftol=6.e-8))
 print(res.message,res.nit,len(hi),flush=True)
 assert res.success
 out=limite(am,kt,hi,np.r_[0.,res.x])[1:]
 # Mantener sólo los nodos necesarios para completar el pie del talud.
 out[out<.0045]=0.
 delta=np.zeros(h.shape);delta.ravel()[ids]=out
 # Ajuste suave de nodos adyacentes donde el perfil de la ladera no sigue el borde.
 for rep in range(2):
  med=ndi.gaussian_filter(delta,.79).ravel()[ids]
  q=np.maximum(out,np.minimum(.86*med,maximo))
  out=limite(am,kt,hi,np.r_[0.,q])[1:];delta.ravel()[ids]=out
 delta[delta<.0045]=0.
 yf=np.float32(y+delta)
 control=p[:,1]-suelo(p[:,::2],yf)
 gap=control-np.minimum(.071,prev)
 assert min(gap)>-.000012 and np.all(yf>=y)and np.min(control[(control<prev-.00001)])>.07097,(gap.min(),control[(control<prev-.00001)].min())
 v1=mid[:,1]-suelo(mid[:,::2],yf);assert (v1-v0).max()<.00001
 assert np.max(yf-y)<.48 and not np.any((yf!=y)&trazar())
 assert not np.any((yf!=y)&ndi.maximum_filter(cierres()|campo['nucleo']|vigente()['respeto'],3))
 dist=leng(mid[:,::2]-v20)
 k=v0-v1>.003;local=dist<34
 def dato(m):
  return dict(longitud=longitud[m].sum(),antes=np.percentile(v0[m],[5,50,90,95,100]),ahora=np.percentile(v1[m],[5,50,90,95,100]),mejor=longitud[m&k].sum())
 mark=dict(nodos=int((yf!=y).sum()),pico=np.max(yf-y),tratado=dato(k),pista=dato(local),control=len(p),minimo=float(gap.min()),mas28=[longitud[v0>.28].sum(),longitud[v1>.28].sum()])
 print(mark,flush=True)
 q=np.array(t0['feet'])[None,::2];print('posición fotográfica',suelo(q,yf),suelo(q,y))
 np.save(dest/'altura_prueba.npy',yf);(dest/'ajuste_arcen.json').write_bytes(enc(mark))
if __name__=='__main__':hacer()
