from piedra_calle import *
def imprimir_suelo(dest):
 t0=time.monotonic();dest.mkdir(exist_ok=True,parents=True)
 d=preparar_campos();print('Campos',round(time.monotonic()-t0,1),flush=True)
 color0=np.empty(DIM+(3,),np.uint8)
 h,r,s=(np.empty(DIM,dtype=F)for i in range(3))
 master=(color0,h,r,s)
 for j in range(0,DIM[0],485):
  z=np.s_[j:j+485]
  band={k:q[z].astype(F,copy=False)for k,q in d.items()}
  vals=pintura(j,band)
  for a,b in zip(master,vals):
   assert np.isfinite(b).all()
   a[z]=b
  print('hilada',j,round(time.monotonic()-t0,1),flush=True)
 del d;del band;del vals
 gc.collect()
 atlas=[np.empty((4096,4096)+q.shape[2:],q.dtype) for q in master]
 # El medio píxel se descuenta antes de proyectar. Mantener el sentido de las normales en las dos reservas giradas.
 for k,x,y,X,Y in [('lonja',0,0,4096,2060),('calle',0,2060,4096,3800),('fondo',0,3800,4096,4096),('costado',2396,1400,3820,1720)]:
  for v in range(y,Y,412):
   u0=np.arange(x,X,dtype=F)+.5;v0=np.arange(v,min(v+412,Y),dtype=F)+.5
   a,b=papelXY(k,u0[None,:],v0[:,None])
   i=np.clip(np.rint((a-x0)*K-.5).astype(int),0,DIM[1]-1)
   j=np.clip(np.rint((y0-b)*K-.5).astype(int),0,DIM[0]-1)
   for arr,ori in zip(atlas,master):arr[v:v+len(v0),x:X]=ori[j,i]
 del master
 escribir(dest,'lonja',*atlas,.98)
 print('Total',round(time.monotonic()-t0,2),flush=True)
if __name__=='__main__':imprimir_suelo(Z/sys.argv[1]/'texturas')
