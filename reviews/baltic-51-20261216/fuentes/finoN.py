from tallerN import *
def enlace(p,q):
 assert p.is_file()
 q.parent.mkdir(exist_ok=True,parents=True)
 if not q.exists():os.link(p,q)
 assert sha(q)==sha(p)
def parcial(out,items):
 fijar()
 for name in ['mezcla.json','project/'+capa,'project/'+capaN,'project/'+pesos]:
  enlace(salida/name,out/name)
 for k in nuevas:
  a=read(out/'mezcla.json')['regiones'][k]
  assert np.allclose(marcoN(k),[*a['centro'],a['lado']],rtol=0.,atol=.000001)
 taller51.aluvion=aluv
 taller51.build=crear
 taller51.make(out,items)
 if not (out/'native.log').exists():native(out)
if __name__=='__main__':parcial(D/'Nf',[19400239,19399028,*[i for i in ext if i!=19399028]])
