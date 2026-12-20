from ramal import *
def rounded():
 g=before('P')
 for x,z,y in [(2028,5268,4.24),(2028,5274,4.94),(2034,5274,3.54),(2034,5268,3.25),(2034,5262,3.63),(2034,5256,3.11),(2034,5298,2.553),(2034,5292,2.54),(2034,5286,2.734),(2040,5286,2.599),(2040,5280,2.702),(2040,5274,2.687),(2046,5262,2.104),(2046,5256,1.938)]:
  g[where(x,z)]=y
 return rootsafe(g)
def profile_now():
 g=rounded()
 for k,h in [('antes',grid),('ahora',g)]:
  angle(h)
  c,v,b=data('P')
  for t in (c,v):
   w=wet(t,h,b,win['P']);largest=components(w)[0]
   lips=[(q.bounds[3]-q.bounds[1]) for q in components(largest.buffer(-.85))]
   print(k,'rango Z',max(lips),'area',largest.area,'otras',[round(p.area,3)for p in components(w)[1:4]])
 limits('P',g);drawp(g,'controlP')
 print('elevacion',np.max(g-grid),'rebaja',np.max(grid-g))
 np.save(P/'Pfinal.npy',g)
if __name__=='__main__':profile_now()
