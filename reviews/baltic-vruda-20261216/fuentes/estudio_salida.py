from contraste import *
def pts(l):
 return np.array([a.coords for a in l.points],dtype=float)
def msource(i):
 return py.P3D(io.BytesIO((D/'I/project/tramos'/Path(model(i)).name).read_bytes()))
def detail():
 for i in [19394389,19395291]:
  a=msource(i);h,g,me,rd=a.lods;p=pos(i)
  print(i,p,xyz(odol(i).model_info.bounding_center))
  for l in [h,g,me,rd]:
   print(len(l.points),len(l.faces),len(l.facenormals),Counter(f.texture.split('\\')[-1] for f in l.faces),np.round((pts(l)+p).min(0),3),np.round((pts(l)+p).max(0),3))
  if i!=19394389:continue
  t=pts(rd)+p
  ix=np.unique([v.point_index for f in rd.faces if 'gravel'in f.texture for v in f.vertices])
  wi=np.unique([v.point_index for f in rd.faces if 'water'in f.texture for v in f.vertices])
  print('bounds water',t[wi].min(0),t[wi].max(0))
  ix=ix[(t[ix,0]>5206)&(t[ix,0]<5216)&(t[ix,2]>5884)&(t[ix,2]<5893)]
  v=t[ix];y=alturas(v[:,0],v[:,2])
  print('roi',len(v))
  for j,q,groundY in zip(ix,v,y):
   if 5887.4<q[2]<5889.9:print(int(j),q.round(3),round(q[1]-groundY,3))
  print('Geo',pts(g)[:6].round(4),[[v.point_index for v in f.vertices]for f in g.faces[:8]])
  print('RD',pts(rd)[:3].round(4),[[v.point_index for v in f.vertices]for f in rd.faces[:3]])
  for tname in ('stone','gravel','streams_flow'):
   vals=np.unique([v.point_index for f in h.faces if tname in f.texture for v in f.vertices])
   u=pts(h)[vals]+p
   print(tname,'bbox',u.min(0).round(2),u.max(0).round(2),'en zona',((u[:,0]>5205.)&(u[:,2]<5891.7)&(u[:,1]>3.62)).sum())
if __name__=='__main__':detail()
