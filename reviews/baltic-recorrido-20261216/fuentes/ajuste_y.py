from resaltes import *
from ribazos_u import recortar
import ribazos_v
from brotes import brotes
ribazos_v.prado=brotes
from ribazos_v import plantas
sets=[('Vruda · confluencia',5334,6048,[16829719,19395291]),('Vruda · salida',5214,5892,[19394389]),('Tigoda · entrada',11400,6762,[16828130])]
def corregir(i,tree,a,T):
 m=mW(i);assert len(m.lods)==4
 h,g,me,rd=m.lods;p=ubicR(i)
 if i==16828130:recortar(h)
 old=totria(rd,[f for f in rd.faces if 'gravel'in f.texture])+p
 pre=totria(h,[f for f in h.faces if 'gravel'in f.texture])+p
 pts=points(rd)+p
 ix=np.unique([u.point_index for f in rd.faces if 'gravel'in f.texture for u in f.vertices])
 assert not set(ix)&{u.point_index for f in rd.faces if 'water'in f.texture for u in f.vertices}
 v=pts[ix];q=v[:,::2];d,j=tree.query(q)
 # Ajustar la arista al suelo en una franja suavizada. Los tres extremos tocan otras láminas.
 y=suelo(T,*q.T);b=np.maximum(lamina(a['vista'][0],q),lamina(a['agua'][0],q))
 amp=np.maximum(0,v[:,1]-np.maximum(y-.084,b-.114))
 factor=fade((2.26-d)/1.77)
 if i==19394389:factor*=fade((v[:,0]-5204.)/3.2)
 if i==16828130:factor*=np.maximum(fade((6764.8-v[:,2])/1.54),.42*fade((1.45-np.linalg.norm(q-[11399.25,6772.24],axis=1))/1.27))
 dy=np.zeros(len(pts))
 dy[ix]=amp*factor
 if i==16829719:
  # Replegar la franja oscura que sobresalía en dos segmentos secos de la orilla alta.
  dy[ix]=np.maximum(dy[ix],np.maximum(0,v[:,1]-np.maximum(y-.28,b-.101))*fade((4.-abs(q[:,1]-6051.))/1.94)*fade((5345.3-q[:,0])/1.84))
 if i==16828130:
  # Cubrir la junta oblicua entre el primer perfil y el inicio de la sección densa.
  k=ix[np.linalg.norm(q-[11398.29,6773.15],axis=1)<.056]
  assert len(k)
  dy[k]=np.maximum(dy[k],pts[k,1]-1.658)
 for j in ix:rd.points[j].coords=tuple(pts[j]-[0,dy[j],0]-p)
 post=totria(rd,[f for f in rd.faces if 'gravel'in f.texture])+p
 # Mantener en su apoyo los cantos del borde y reponer las matas de la entrada según la nueva superficie.
 if i in (19394389,16828130):ajustar_cantos(h,p,old,post)
 use={u.point_index for f in h.faces if 'gravel'in f.texture for u in f.vertices}
 eta=points(h)+p
 drop=old.copy();drop[:,:,1]-=post[:,:,1]
 diff=lamina(drop,eta[:,::2]);diff[diff<0]=0
 dist,j=cKDTree(q).query(eta[:,::2]);good=(dist<.00009);diff[good]=dy[ix[j[good]]]
 mover(h,p,use,diff)
 for l in [h,rd]:normales(l,[f for f in l.faces if 'gravel'in f.texture])
 fisico(m,post,p)
 if i==16828130:plantas(h,p,post,a['vista'][0],i,189)
 vertices(h,[points(m.lods[1]).min(0),points(m.lods[1]).max(0),points(me).min(0),points(me).max(0)])
 setbounds(h,centro(i))
 print(i,'ajustados',int((dy>0).sum()),'max',round(dy.max(),3))
 return m,post,totria(h,[f for f in h.faces if 'gravel'in f.texture])+p
def sumar(a,b,ids):
 new=a.copy()
 for key in ['gravaV','grava']:
  t,ix=a[key];sel=~np.isin(ix,ids)
  new[key]=(np.vstack([t[sel]]+[b[i][key] for i in ids]),np.hstack([ix[sel]]+[np.full(len(b[i][key]),i) for i in ids]))
 return new
def evaluar(a,b,ids,T):
 log=[]
 for k,w in (('gravaV','vista'),('grava','agua')):
  for scene in [a,b]:
   p=salientes(scene,ids,T,k,w)
   print(k,[(int(i),len(q),round(float(d.max()),3),q[np.argmax(d)].round(2).tolist()) for i,q,d in p])
   log.append(dict(muestras=sum(len(q)for i,q,d in p),pico=max([float(d.max()) for i,q,d in p]+[0])))
 return log
def run(box,saveit):
 G[:]=np.load(D/'ribazos/relieve.npy')
 if saveit:preparo(box)
 result={};log={}
 for tit,x,z,ids in sets:
  a=sector(x,z,66)
  v=salientes(a,ids,G0,tol=.061)
  tree=cKDTree(np.vstack([q[:,::2]for i,q,d in v]))
  aux={}
  for i in ids:
   m,b,t=corregir(i,tree,a,G)
   if saveit:result[i]=nmodelo(box,i,m,cauce=tit)
   aux[i]={'gravaV':t,'grava':b}
  log[tit]=evaluar(a,sumar(a,aux,ids),ids,G)
 if saveit:
  finish(box,result);save(box/'ajuste.json',log)
if __name__=='__main__':run(D/sys.argv[1],len(sys.argv)>2)
