from saba_cantos import *
def validar(obra):
 t,a,b=viejo()
 with np.load(obra/'salida.npz')as v:z=v['vista'];r=v['gravaV'];p=v['piedras'];ph=v['grava']
 assert np.array_equal(t,np.load(obra/'terreno.npy'))
 assert clave(b)==clave(r)and clave(ph)==clave(np.vstack([r,p]))
 assert not clave(prim()[0])-clave(z)
 gd=Plano(r);bed=Plano(np.vstack([r,p]));w=Plano(z);w0=Plano(a)
 q,i=red(4782,4824,5352,5406,.0625);ya=suelo(q,t)
 def evalua(pl):
  return np.hstack([pl.top(pts)for pts in np.array_split(q,18)])
 yb=np.maximum(ya,evalua(gd));yc=np.maximum(ya,evalua(bed))
 y=evalua(w);y0=evalua(w0)
 s,n=sn(q);out=[]
 for c in [.55,.65,.70,.75,.80,.85,.95]:
  viejo1=np.maximum(y0,c)>yb
  nuevo=np.maximum(y,c)>yb
  delta=int(np.sum(viejo1!=nuevo))
  disponible=np.maximum(y,c)>yc
  completo=disponible.reshape(865,673)
  m,k=ndi.label(completo,np.ones((3,3)));areas=np.sort(np.bincount(m.ravel())[1:])[::-1]/(16**2)
  ixs=np.flatnonzero(disponible!=viejo1)
  # Sólo cambian las piedras sumergidas y el tránsito sobre ellas. Un cauce conectado, también entre rocas.
  assert delta<=25 and np.max(areas[1:],initial=0)<.115 and not np.any(abs(n[ixs]-curva(s[ixs]))<1.17),(c,delta,areas[:5],len(ixs))
  out.append(dict(nivel=c,partes_m2=areas,modificados=len(ixs),diferencia_sin_piedras=delta))
  if c==.85:np.savez_compressed(obra/'arena.npz',p=q[disponible].astype('f'))
 for v in read(D/'B1/ribera.json')['cambios']:
  assert cKDTree(q[np.maximum(y,.85)>yc]).query(v['pos'])[0]>2.3
 print('Agua',[(v['nivel'],len(v['partes_m2']),v['modificados'])for v in out],flush=True)
 save(obra/'control_c.json',out)
def enlazar(p,q):
 assert p.is_file()and p.parent.parent==D and q.parent.parent==D
 if not q.exists():os.link(p,q)
 assert q.samefile(p)
def realizar(nombre,via,rapido):
 base=D/'B1';root=D/nombre;root.mkdir(exist_ok=True)
 obra=D/rapido
 if not (obra/'control_c.json').exists():validar(obra)
 a=read(base/'ribera.json');a.update(carpeta=rapido,anterior=a['carpeta'],modelo=read(obra/'obra.json'),control_c=read(obra/'control_c.json'))
 save(root/'ribera.json',a)
 save(root/'acabado.json',dict(via=via,piel='piel3',rapido=rapido,base=read(base/(pack+'.json'))['mapa'],prueba='B'))
 for n in ['baltic_trial.wrp','wrp.json','arbolado.json','vegetacion.npz','reubicadas.json','perfiles.json','litoral.json','rendimiento.json','densidad.npz','reparto4.json']:enlazar(base/n,root/n)
 enlazar(base/'llegadas3.json',root/'llegadas4.json')
 print('listo',root,flush=True)
if __name__=='__main__':realizar(*sys.argv[1:])
