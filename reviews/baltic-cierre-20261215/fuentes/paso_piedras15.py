from inspeccion_tigoda import *
i=16832978;window=(8427,7564,11);a=[8420.,7570.];b=[8434.,7556.]
def diameter(w):
 if not spans(w,[a,b],0):return 0.
 lo=0.;hi=1.5
 for _ in range(14):
  mid=.5*(lo+hi)
  if spans(w,[a,b],mid):lo=mid
  else:hi=mid
 return round(2*lo,3)
def stones():
 report={}
 for j,layer in [(1,'vista'),(0,'contacto')]:
  terrain_s=pair[j].local('lechos',*window)
  stream=pair[j].local('laminas',*window)
  rock=tri(obj(i).lods[0 if j else 5],pose(i))
  wet0=normalized(wet(stream,g,terrain_s,window))
  wet_r=normalized(wet(stream,g,np.vstack([terrain_s,rock]),window))
  c=wet0.difference(wet_r)
  print(layer,diameter(wet0),diameter(wet_r),c.area,[(round(p.area,3),extent(p)) for p in components(c) if p.area>.002][:8])
  info=dict(anclas=[a,b],roca=i,lamina=diameter(wet0),con_piedras=diameter(wet_r),ocupado_m2=c.area,paso=spans(wet_r,[a,b],0))
  report[layer]=info
 save(P/'suyda.json',report)
if __name__=='__main__':stones()