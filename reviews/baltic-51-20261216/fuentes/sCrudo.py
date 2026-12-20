from sPlano import *
from sSuma import rv
def sector(n,margin=0):
 x,z,L=zonas[n]
 return con_base(x,z,L*.5+margin)
def report(n,margin):
 print(n)
 for i in sector(n,margin):
  g,w,t,u=prev(i)
  p=pose(i)
  a=np.vstack([q for q in (g,w,t,u)if len(q)])
  j=lambda v:' '.join('%.2f'%e for e in v)
  print(i,model(i).split('/')[-1][:-4],j(p[-1]),j(a.min((0,1))),j(a.max((0,1))),tuple(map(len,(g,w,t,u))),'R'if str(i)in rv else '','J'if i in hcat else '')
if __name__=='__main__':
 cambiar(bajo)
 for n in sys.argv[1:]:report(n,1.)
