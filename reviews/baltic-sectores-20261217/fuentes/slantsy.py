from acceso_fino import *
def mover(root):
 t=np.load(C/'hu.npy');l=read(root/'reparto3.json');s=next(q for q in l if q['id']=='L2339')
 p=np.array(s['p']);a=np.asarray(s['enlace'])
 m=vigente()['agua']|vigente()['orillas']|mascara2()['tren'];campo0=hum|rv|campo['navegable']|campo['apoyos']
 ix=np.flatnonzero(leng(xz-p)<105.)
 with np.load(root/'vegetacion.npz')as u:mover={i:j for i,j in zip(u['planta'][u['traslado']],u['nuevo'][u['traslado']].astype(float)-u['antes'][u['traslado']])}
 w=raices[ix].astype(float)
 for j,k in enumerate(ix):
  if k in mover:w[j]+=mover[k]
 geom=sh.STRtree(silueta(ix,w,max_alt=2.6));pies=sh.STRtree(sh.points(w[:,::2]))
 hojas=bajo(ix,2.25);coords,inds=sh.get_coordinates(hojas,return_index=True)
 ramas=sh.STRtree(sh.set_coordinates(hojas,coords+(w[:,::2]-xz[ix])[inds]))
 base=tablero()['carretera'];q=base.data[base.query_ball_point(a,20.)].round(2)
 rng=np.random.default_rng(4332)
 u=np.linspace(0,1,25)
 u0=u[None,:,None];e=1.-u0
 score=1.e6;mejor=None
 print(len(q),'cerca inicio',[(round(b.query_nearest(sh.Point(p),return_distance=True)[1][0],2))for b in (pies,geom,ramas)],'q',flush=True)
 for j in range(6):
  n=2700;fin=q[rng.integers(len(q),size=n)]
  v=fin-p;der=perp(unit(v));largo=leng(v)[:,None]
  mano1=p+v*rng.uniform(.18,.45,size=(n,1))+der*rng.uniform(-15,15,size=(n,1))
  mano2=p+v*rng.uniform(.48,.82,size=(n,1))+der*rng.uniform(-15,15,size=(n,1))
  c=p*e**3+3.*e*e*u0*mano1[:,None]+3*e*u0*u0*mano2[:,None]+fin[:,None]*u0**3
  lineas=sh.linestrings(c)
  d=distancias(pies,lineas,9);val=d>2.54
  g=distancias(geom,lineas,9);r=distancias(ramas,lineas,9)
  val&=(g>1.)&(r>.57)
  un=unit(np.diff(c,axis=1));curva=np.max(leng(np.diff(un,axis=1)),1)
  costo=sh.length(lineas)+curva*36.+leng(fin-a)*.16+np.maximum(1.-r,0.)*4.
  print(j,val.sum(),flush=True)
  for i in np.argsort(costo+1.e7*~val)[:96]:
   if not val[i]or costo[i]>score:break
   pts=c[i].round(3);z=equi(pts,.16)
   if (m[grid(*z.T)]|campo0[celda(*z.T)]).any():continue
   pendiente=max(abs(np.diff(suelo(z,t)))/np.maximum(leng(np.diff(z,axis=0)),1.e-6))
   if pendiente>.18:continue
   score=costo[i];mejor=dict(enlace=fin[i].tolist(),acceso=round(float(cum(pts)[-1]),1),orientacion=round(float(np.degrees(np.arctan2(*(pts[1]-p))))%360,1),revisar=0,
    pendiente=round(float(pendiente)*100,1),tramo=pts.tolist(),paso_libre=round(min(g[i],8.),2),ramaje=round(min(r[i],8.),2),raiz_min=round(min(d[i],8.),2))
 if mejor:
  print('enlace',mejor['enlace'],mejor['acceso'],mejor['ramaje']);s.update(mejor)
 else:print('sin curva ideal')
 save(root/'reparto4.json',l)
if __name__=='__main__':mover(D/'B1')
