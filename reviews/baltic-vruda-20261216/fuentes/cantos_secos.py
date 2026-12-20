from estudio_salida import *
from puntos_foto import cast
def near():
 i=19394389;m=msource(i);h,g,me,rd=m.lods;p=pos(i)
 t=pts(rd)+p
 ix=np.unique([v.point_index for f in rd.faces if 'gravel'in f.texture for v in f.vertices])
 v=t[ix];n0=21*39
 print('indices',len(ix),ix.min(),ix.max(),np.array_equal(ix,np.arange(n0)))
 q=t[:n0].reshape(21,39,3)
 x,y,z=q.reshape(-1,3).T;tg=alturas(x,z).reshape(q.shape[:2]);lift=q[:,:,1]-tg
 print('fuera',np.around(q[0,[24,26,28,30,32,34,36,38]],3))
 print('suelo / exceso')
 for j in range(24,39):
  print(j,np.round(tg[:9,j],1).tolist(),np.round(lift[:9,j],2).tolist())
 for n,l in enumerate(m.lods):
  if n==2:continue
  t=pts(l)+p
  print('lod',n,'ymax',np.argmax(t[:,1]),t[np.argmax(t[:,1])].round(2),'min',t[np.argmin(t[:,1])].round(2))
 print('objetos')
 for a in tab[np.hypot(tab['matrix'][:,9]-5211.,tab['matrix'][:,11]-5888)<6.65]:
  n=names[a['model']]
  print(int(a['ids']),n.split('/')[-1],np.round(a['matrix'][9:].astype(float),2))
def chorro():
 xy=np.array([[5348.74,6047.44],[5348.88,6047.64],[5349.02,6047.54],[5348.66,6047.54]])
 for i in [19399459,19395291,16829719,19395290]:
  o=odol(i)
  l=o.lods[0]
  print(i,[n.split(chr(92))[-1] for n in l.textures])
  for n in l.textures:
   t=triangles(i,l,lambda q:q==n.lower())
   a=raster(t,5348.87,6047.52,.0125,161)
   if a.max()<-80:continue
   print(n.split(chr(92))[-1],np.mean(a>-80),np.round(a[::40,::40],2).tolist())
def estribo():
 k='ORET'
 f=next(q['frames'][0]for q in read(O/'Baltic-Recorrido-Fotos/indice.json')['items'] if q['id']==k)
 t0=[];ids=[]
 for i in [19400221,19400222,19400220]:
  l=odol(i).lods[0]
  print(i,model(i),pose(i)[3],l.textures[:5])
  for j,tex in enumerate(l.textures):
   t=triangles(i,l,lambda q:q==tex.lower())
   t0.append(t);ids.extend([(i-19400220)*100+j]*len(t))
 a=np.vstack(t0);b=np.array(ids)
 for x,y in [(1465,750),(1444,750),(1449,792),(1426,793),(1519,747),(1486,619)]:
  print(x,y,[cast(f,x,y,lens,a,b)for lens in [844,896,941]])
if __name__=='__main__':
 for p in sys.argv[1:]:dict(near=near,chorro=chorro,estribo=estribo)[p]()
