from entradas import *
from ramaje import bajo
from scipy.interpolate import CubicSpline
from copy import deepcopy
def acortar(bas):
 out=read(bas/'pueblos.json');net=tablero();mod=Accesos(bas,'hu')
 z=mod.arbol;p=mod.a;cls=mascara2()['tren'];ajustes=[]
 t=mod.t
 def exam(s):
  c,f=np.asarray(s['p']),np.asarray(s['enlace'])
  if s['clase']=='lancha':
   s.update(tramo=[s['p']],paso_libre=None,ramaje=None,raiz_min=None)
   return
  margin=z.query_ball_point(c,np.linalg.norm(c-f)+38)
  ix=np.array(margin,dtype=int);los=p[ix];w=raices[ix].copy();w[:,::2]=los
  geom=sh.STRtree(silueta(ix,w,max_alt=2.6))
  hojas=bajo(ix,2.25);coords,inds=sh.get_coordinates(hojas,return_index=True)
  ramas=sh.STRtree(sh.set_coordinates(hojas,coords+(los-xz[ix])[inds]))
  base=net[s['clase']]
  cerca=base.query_ball_point(f,14.4);pun=base.data[cerca].round(2)
  orden=np.argsort(leng(pun-f));pts=pun[orden]
  minimo=1.e7;datos=None
  for off in [0.,1.4,-1.4,2.9,-2.9,4.6,-4.6,6.8,-6.8,9.,-9.]:
   if abs(off)*.97>minimo:break
   tt=np.linspace(0,1,16);vec=pts-c
   way=c+tt[None,:,None]*vec[:,None]+perp(unit(vec))[:,None]*off*(4*tt*(1.-tt))[None,:,None]
   xx=sh.linestrings(way);long=sh.length(xx)
   dp=distancias(geom,xx,8.);dd=distancias(ramas,xx,8.)
   if len(ix):
    a=sh.distance(xx[:,None],sh.points(los)[None]);counts=np.sum(a<=2.514,1);rad=a.min(1)
   else:counts=np.zeros(len(pts),int);rad=np.full(len(pts),900.)
   costo=1000*np.maximum(.85-dp,0)+44*np.maximum(.57-dd,0)+counts*11+.49*leng(pts-f)+.97*abs(off)+.14*np.maximum(0.,long-leng(c-f))
   elig=np.argsort(costo)
   for i in elig:
    if costo[i]>=minimo:break
    if long[i]>max(s['acceso']+15,18)or abs(off)>long[i]*.32:continue
    q=np.round(way[i]if off else way[i,[0,-1]],3)
    r=equi(q,.15);j=grid(*r.T)
    if np.any(mod.agua[j]|cls[j]|mod.reserva[celda(*r.T)]):continue
    yy=suelo(r,t);g=np.max(abs(np.diff(yy))/np.maximum(leng(np.diff(r,axis=0)),1.e-6))
    if g>.18:continue
    minimo=costo[i]
    datos=dict(enlace=q[-1].tolist(),acceso=round(float(cum(q)[-1]),1),orientacion=round(float(np.degrees(np.arctan2(*(q[1]-q[0]))))%360,1),revisar=int(counts[i]),
      pendiente=round(float(g)*100,1),tramo=q.tolist(),paso_libre=round(min(dp[i],8.),2),ramaje=round(min(dd[i],8.),2),raiz_min=round(min(rad[i],8.),2))
  assert datos is not None,s['id']
  if s['enlace']!=datos['enlace']or len(datos['tramo'])>2:ajustes.append(s['id'])
  if s['revisar']or datos['paso_libre']<.85 or datos['ramaje']<.57:print(s['id'],s['revisar'],'->',datos['revisar'],datos['paso_libre'],datos['ramaje'],datos['acceso'],flush=True)
  s.update(datos)
 for s in out:exam(s)
 print('ajustes',ajustes,'mínimos',min(a['paso_libre']for a in out if a['paso_libre']is not None),min(a['ramaje']for a in out if a['ramaje']is not None),flush=True)
 save(bas/'reparto.json',out)
if __name__=='__main__':acortar(D/sys.argv[1])
