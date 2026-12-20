from sCrudo import *
import sSuma
import sCrudo
sCrudo.rv=sSuma.rv
sec={"L":(3132,3180,4104,4158),"Z":(1380,1434,1092,1158),"T":(11262,11298,6534,6576),"C":(11280,11322,6576,6600),"F":(11118,11148,8712,8736)}
def limites0(n):
 x1,x2,z1,z2=sec[n]
 px,pz=tab['matrix'][:,9::2].T
 return tab[(px>=x1-6)&(px<=x2+6)&(pz>=z1-6)&(pz<=z2+6)]
def ngrid(n):
 wet,cover,digest=wet0()
 M={k:m for k,m in np.load(D/'limites.npz').items()}
 print('capas',list(M))
 x1,x2,z1,z2=sec[n];X=range(x1,x2+1,6)
 print('  z /x',*['%7d'%x for x in X])
 for z in range(z2,z1-1,-6):
  vals=[]
  for x in X:
   ix=2047-z//6,x//6
   a=''.join(k[0]for k in M if M[k][ix] and k!='humedal')
   tag='*'if wet[ix]else':'if M['humedal'][ix]else''
   vals.append(('%4.2f%s%s'%(ground[ix],tag,a)).ljust(7))
  print('%6d'%z,*vals)
def linfo(i):
 try:g,w,t,u=prev(i)
 except Exception:return 
 j=lambda v:' '.join('%.2f'%e for e in v)
 p=pose(i)
 print(i,model(i).split('/')[-1][:-4],j(p[-1]),*[('%.3f..%.3f'%(s[:,:,1].min(),s[:,:,1].max()))if len(s)else '-'for s in (w,u)],'v'if str(i)in sSuma.rv else '.')
def report0(n):
 ngrid(n)
 tree=[]
 for row in sorted(limites0(n),key=lambda a:int(a['ids'])):
  i=int(row['ids']);v=model(i)
  if v.startswith('dz/plants'):tree.append(tuple(pose(i)[-1,::2].round(1)))
  elif v.startswith(('dz/water/','baltic_water_v30/')):linfo(i)
  else:print(v,i,np.round(pose(i)[-1],2))
 print('árboles',len(tree),np.round(tree[:30],2).tolist())
if __name__=='__main__':
 cambiar(bajo)
 for n in sys.argv[1:]:report0(n)
