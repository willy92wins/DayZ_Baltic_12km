from corteR4 import *
asigna={'T102-0':16831530,'T102-1':16831528,'T102-2':16831530,'TOS1-0':16831539,'TOS1-2':16831540}
def who(n):
 return asigna.get(n,tramos[ids0[n][0]][-1])
def acepta(q,pre):
 if not q['valido']:return False
 v,f=q['v'],q['f']
 if v['c'][0]>pre['v']['c'][0]-3.2 or v['a'][0]>pre['v']['a'][0]+1.5 or v['a'][1]>pre['v']['a'][1]+6.:return False
 if f['c'][0]>pre['f']['c'][0]+7. or f['a'][0]>pre['f']['a'][0]+6.5:return False
 return True
def puntuar(q):
 f,v=q['f'],q['v']
 return ranking(q)+.55*max(v['c'][0]-32.,0.)+2.5*max(v['c'][0]-43.,0.)+2.5*v['expuesto_m']+.001*q['caras']
def elegir(n,versions,tar):
 k,i=ids0[n];d=info(k,i,.047)
 pre=checkR(d,[])
 target=who(n)
 result=[]
 for ve in versions:
  f=F/ve/f'{n}.npy'
  if not f.exists():continue
  t=np.load(f)
  if target==16820633:tol,st=.0088,1.04
  else:tol,st=.005,.87
  tab,err=reduce(t,tol,st)
  q=checkR(d,tab)
  a=acepta(q,pre)
  if not a:
   b=checkR(d,t)
   if acepta(b,pre):
    tab,err=reduce(t,.00275,.79)
    q=checkR(d,tab)
    a=acepta(q,pre)
  m=dict(sistema=ve,entrada=sha(f),error_m=err,original=len(t),puntos=round(puntuar(q),3),aceptable=a,final=q)
  result.append((m,tab))
 ok=sorted([u for u in result if u[0]['aceptable']],key=lambda u:u[0]['puntos'])
 act=dict(caso=n,pos=d['centro'],modelo=target,previo=pre,opciones=[u[0]for u in result])
 if ok:
  m,u=ok[0]
  act['ganador']=m
  dest=tar/f'{n}.npy'
  if not dest.exists():np.save(dest,u)
  assert np.array_equal(u,np.load(dest))
  act['huella']=sha(dest)
 print(n,round(pre['v']['c'][0]),'->',*[(u['sistema'],round(u['final']['v']['c'][0]),round(u['final']['f']['c'][0]),u['final']['caras'])for u,_ in ok[:1]],flush=True)
 if not ok:print(' limites',[(m['sistema'],m['final']['v']['c'][0],m['final']['valido'],m['final']['pendiente'])for m,t in result])
 save(tar/f'{n}.json',act)
 return act
def elegirTodos(tar,versions,names):
 cambiar(bajo)
 tar.mkdir(exist_ok=True,parents=True)
 for n in names:
  if not(tar/f'{n}.json').exists():elegir(n,versions,tar)
if __name__=='__main__':elegirTodos(F/'R4sel',['R1','R2','R3','R4'],sys.argv[1:]or ids0)
