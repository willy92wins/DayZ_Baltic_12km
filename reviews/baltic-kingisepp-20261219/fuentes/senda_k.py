"""Camino de reparto. Trazado de radio amplio por los claros sin modificar su relieve."""
from solar_k import *
from scipy.interpolate import CubicSpline
from scipy.optimize import minimize
import arbolado as hb
def resolver():
 ini=calle('K01',[-18.5,0]);fin=calle('K02',[0,10.81])
 guia=np.array([ini,[3671.65,6888.06],[3677.,6890.66],[3690,6888.15],[3707,6879],[3726,6876],[3745,6873],[3765,6863],[3782,6861],[3800,6864.9],[3822,6868.8],[3841,6866.4],[3859,6859.89],[3883,6855.85],[3900,6854.16],[3915,6854.9],[3929,6859],[3935,6860.1],fin])
 cur=CubicSpline(guia[:,0],guia[:,1],bc_type=((1,1.06),(1,-.089)))
 x=np.linspace(ini[0],fin[0],438)
 cx=np.r_[ini[0],np.arange(3678,3932,9.),fin[0]]
 B=CubicSpline(cx,np.eye(len(cx)),bc_type=((1,np.zeros(len(cx))),(1,np.zeros(len(cx)))))(x)[:,1:-1]
 B[:,0]=0.;B[:,-1]=0.
 ref=cur(x)
 vec=[o for o in recorte()if o['flora'] and 3655<o['raiz'][0]<3955 and 6833<o['raiz'][1]<6915]
 p=np.array([o['raiz']for o in vec]);rad=np.array([o['radio']for o in vec])
 esp=[arbolado()[o['modelo']]['tipo']for o in vec]
 tronco=np.array([t in ('conifera','conífera','frondosa') for t in esp])
 w=np.where(tronco,6.,1.54)
 um=np.where(tronco,rad+2.03,np.maximum(rad,np.array([o['copa']for o in vec])*.76)+1.62)
 # Radios inscritos en torno a las celdas no secas de 6 m, incluyendo toda la anchura.
 yx=np.argwhere(hb.humedad()!=0)
 mo=np.stack([yx[:,1]*6,(2047-yx[:,0])*6],axis=1)
 moj=mo[(mo[:,0]>3648)&(mo[:,0]<3955)&(mo[:,1]>6832)&(mo[:,1]<6918)]
 p=np.vstack([p,moj]);esp.extend(['protegido']*len(moj))
 w=np.r_[w,np.full(len(moj),124.)];um=np.r_[um,np.full(len(moj),7.27)]
 ii,jj=np.nonzero(np.abs(p[:,0,None]-x[None,:])<10)
 dx2=(p[ii,0]-x[jj])**2
 dif=x[1]-x[0];esc=np.diff(B,2,axis=0)/dif**2;z=np.diff(ref,2)/dif**2
 margen=np.clip((x-ini[0])/11,0.,1.)*np.clip((fin[0]-x)/11,0.,1.)
 def obj(v):
  zz=ref+B@v
  dy=zz[jj]-p[ii,1];dist=np.sqrt(dx2+dy**2+.002)
  s=np.maximum(um[ii]-dist,0.)
  coste=w[ii]*s*s*margen[jj]
  deriv=np.bincount(jj,-w[ii]*2*s*dy/dist*margen[jj],minlength=len(x))
  curva=z+esc@v
  art=curva*np.clip(abs(curva)-.071,0.,None)/(.000001+abs(curva))
  return (coste.sum()+.218*(v@v)+75*sum(curva**2)+2300*sum(art**2),
   deriv@B+.436*v+150*curva@esc+4600*art@esc)
 opciones=[]
 for seed in range(16):
  start=np.random.default_rng(seed+41).normal(0,1.69,len(cx)-2)
  r=minimize(obj,start,method='L-BFGS-B',jac=True,bounds=[(-8.5,8.5)]*len(start),options=dict(maxiter=210,ftol=3.e-9))
  zz=ref+B@r.x
  d=np.sqrt(dx2+(zz[jj]-p[ii,1])**2)
  inv=np.bincount(ii,(d<um[ii]-.34),minlength=len(p))>0
  resultado=r.fun+82*sum(inv)+251*sum(inv[:len(tronco)]&tronco)
  if len(moj) and np.min(d[ii>=len(tronco)],initial=1000)<6.33:resultado+=1.e6
  opciones.append((resultado,r.x))
 v=min(opciones,key=lambda it:it[0])[1]
 q=np.stack([x,ref+B@v],axis=1)
 frente=sh.LineString(q)
 h=cota(q);a=np.degrees(np.unwrap(np.arctan(np.gradient(q[:,1],q[:,0]))))
 long=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]
 radio=180/(np.pi*np.max(abs(np.gradient(a,long))))
 inc=np.abs(np.diff(h)/np.diff(long))
 for forma in [sh.LineString(np.stack([x,ref],1)),frente]:
  ix=sh.distance(forma,sh.points(p))<um-.31
  print('longitud',round(forma.length,2),'afectados',ix.sum(),collections.Counter(np.array(esp)[ix]))
 print('ángulo por tramo',np.round(np.abs(np.diff(a)).max(),2),'radio',round(radio,1),'máxima',round(100*inc.max(),2),'cotas',h.min().round(2),h.max().round(2))
 print('mínima humedad',np.min(sh.distance(frente,sh.points(moj)),initial=10000),q[hb.terreno(q)>0][:3])
 print('agua',collections.Counter(hb.terreno(q)),frente.distance(huella()),frente.distance(huella('pavement')))
 assert np.min(sh.distance(frente,sh.points(moj)),initial=10000)>6.26 and np.all(hb.terreno(q)==0) and radio>8. and inc.max()<.13 and frente.is_simple
 print(sh.get_coordinates(frente.simplify(1.02)).round(1).tolist())
 save(E/'senda.json',dict(estado=MAP,puntos=q,distancia=long[-1],rad_min=radio,pend_max=inc.max(),cotas=h))
 return q
@lru_cache(None)
def senda():return np.array(read(E/'senda.json')['puntos'])
if __name__=='__main__':resolver()
