from balance51 import *
def material(path,k,root=None):
 r=records(path,k);z=series(r)
 for c in cx:
  j=(abs(z['s']-c)<18)
  q=r['wheel'][j]
  rd,_=surfaces(q[:,:,::2],root)
  h0=calc(rd[0][0],q[:,:,::2])
  hg=calc(rd[0][1],q[:,:,::2])
  for l,h in [('rd',h0),('g',hg),('r-g',h0-hg)]:
   e=(h-(q[:,:,1]if l!='r-g'else 0))*1e3
   print(k,c.round(2),l,np.percentile(e,[0,10,50,90,100]).round(3))
  print('gaps',np.c_[z['s'][j],(h0-q[:,:,1]).mean(1)*1000,(hg-q[:,:,1]).mean(1)*1000][::8].round(2).tolist())
if __name__=='__main__':material(before,3)
