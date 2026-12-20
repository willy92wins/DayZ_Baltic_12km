from ribera_viva import *
def pareo(p,vista):
 tree,ids=vista
 idx=tree.tree.query(sh.Point(p),predicate='dwithin',distance=18)
 a=tree.t[idx];fil=a[leng(a.mean(1)[:,::2]-p)<13]
 q=fil[:,:,::2].mean(1)
 eje=np.linalg.eigh(np.cov(q.T))[1][:,-1]
 return unit(eje)
def ejes_de_paso():
 senderos=opciones()
 for k in ['S13d','S14b','S13b']:
  n=next(q for q in read(D/'cortes_actuales.json')['nuevos']if q['id']==k)
  p=np.array(n['xz']);largo=pareo(p,plano_agua('vista'))
  q=np.asarray(senderos[k]);s=cum(q)
  if (q[-1]-q[0])@perp(largo)<0:largo=-largo
  yield k,p,largo,perp(largo)
def perfiles():
 for k,p,n,f in ejes_de_paso():
  print(k,p,n.round(2),flush=True)
  d=np.linspace(-15,15,31);q=p+d[:,None]*f
  t,w=revisar(q);u=suelo(q)
  g=plano_agua('gravaV')[0].top(q)
  print('suelo',u.round(1));print('grava',np.where(g>-.5,g,0.).round(1))
  print('agua',np.where(w>t,w,0.).round(1))
  st=cKDTree(xz).query(q)[0];print('d',np.percentile(st,[0,50,100]).round(2))
if __name__=='__main__':perfiles()
