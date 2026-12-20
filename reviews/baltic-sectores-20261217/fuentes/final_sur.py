from revisar_cauces import *
def acabar():
 root=D/'cauces3';root.mkdir(exist_ok=True)
 base=D/'taller';sol=D/'sol3'
 assert (base/'native.log').is_file()
 for k in (s13,s14):
  prev=np.load(D/'cauces1'/(k+'-fuente.npz'));now=np.load(base/(k+'-fuente.npz'))
  assert all(np.array_equal(prev[n],now[n])for n in ('idx','z','v','a'))
  assert (k==s14)==np.array_equal(prev['r'],now['r'])
  if k==s14:
   for n,t,ref,idx,_ in piezas_sueltas(k,base.name):
    antes=(D/'sol2'/(n+'.npz'));assert np.array_equal(np.load(antes)['sel'],idx)
    put(sol/antes.name,antes.read_bytes())
  else:calcular(sol,k,.0079,crudo=base.name)
 for n in ('wrp.json','baltic_trial.wrp','control_terreno.json','altura_prueba.npy'):
  p=D/'cauces2'/n
  if not (root/n).exists():os.link(p,root/n)
  assert (root/n).samefile(p)
 if not (root/'native.log').is_file():generar('taller','cauces3','sol3')
 if not(root/'obra.json').is_file():revision('cauces3','taller','sol3')
 entorno(root)
 for p in sol.glob('*.npz'):put(root/'agrupaciones'/p.name,p.read_bytes())
 print('Completado',flush=True)
if __name__=='__main__':acabar()
