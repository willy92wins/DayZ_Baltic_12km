from sPlano import *
from sBTaller import celdas,catR
from sSuma import rv as cvp
def reportar(k):
 x,z,L=zonas.get(k,(0,0,0))
 if k in anchorR:
  p=anchorR[k];print(k,np.round(p['feet'],2),np.round(p['target'],2))
  if not L:x,_,z=p['target'];L=22.
 else:print(k)
 for i in sorted(set(reach(x,z,L*.5+.4))|set(con_base(x,z,L*.5+.4))):
  g,w,t,u=prev(i)
  if not len(g) and not len(w):continue
  if len(g)and len(clipped(g,x,z,L*.5+.43))==0:continue
  if not len(g)and len(clipped(w,x,z,L*.5+.43))==0:continue
  k1=cvp.get(str(i),{}).get('sector','J'if i in hcat else '*')
  a=g if len(g)else w
  print(i,k1,Path(model(i)).stem[-11:],len(g),len(w),a.min((0,1)).round(1),a.max((0,1)).round(1))
def lista0():
 for k in tags:
  if k in ('LYC','ZT'):continue
  print(k,[(int(n.split('_')[-1]),len(g))for n,g in parts0().items()if n.startswith(k+'_')])
if __name__=='__main__':
 cambiar(bajo)
 if len(sys.argv)==1:lista0()
 else:
  for k in sys.argv[1:]:reportar(k)
