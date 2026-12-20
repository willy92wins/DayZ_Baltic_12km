from cortes import *
masks=np.load(A/'restricciones.npz')
fixed={k:masks[k]for k in ['firme','tren','grava','apoyos','reserva','humedal','ambiental','navegable','intacto']}
def where(X,Z):
 return (2047-np.rint(np.array(Z)/6).astype(int),np.rint(np.array(X)/6).astype(int))
def near(a,x,z,r):
 return a[(abs(a[:,0]-x)<=r)&(abs(a[:,2]-z)<=r)]
def survey(db,x,z,r,n=383,grid=g0):
 m,w,b=scene(db,grid,x,z,r,n);scale=2*r/(n-1)
 img=draw(m,w,b,scale);d=ImageDraw.Draw(img)
 def pix(a,b):return round((n-1)*.5+(a-x)/scale),round((n-1)*.5-(b-z)/scale)
 t,ids=db.local('laminas',x,z,r,True)
 c=db.local('lechos',x,z,r)
 if len(t):
  edge=join(sh.polygons(flat(t)[:,:,::2])).boundary
  for q in sh.get_parts(edge):
   if q.length>0:d.line([pix(x1,z1) for x1,z1 in sh.get_coordinates(q)],width=1,fill='#ffdc59')
 for k in ['firme','rail']:
  if k not in db.db:continue
  t1=db.local(k,x,z,r)
  for l in t1:
   d.polygon([pix(xx,zz)for xx,y,zz in l],fill='#777777')
 rows=range(int((z-r)//6)+1,int((z+r)//6)+1)
 cols=range(int((x-r)//6)+1,int((x+r)//6)+1)
 for i in rows:
  for j in cols:
   k=2047-i
   y=grid[k,j]
   a,c=pix(j*6,i*6)
   color='#b52511' if fixed['ambiental'][k,j] else '#302f98'if fixed['firme'][k,j]or fixed['tren'][k,j]else '#751558'if fixed['apoyos'][k,j]else '#e35304'if fixed['grava'][k,j]else '#133039'
   d.text((a,c),('%d'%round(100*y)),anchor='mm',font=imgfont(11,True),fill=color)
 for tx,ty,tz in near(rootpts,x,z,r):
  a,c=pix(tx,tz);d.ellipse((a-2,c-2,a+2,c+2),fill='#e21d1b')
 return img
rootpts=np.load(Path(os.environ['PAS_HOME'])/'origen/plantas.npy')['matrix'][:,9:]
locations={5:(5895,1215,33),17:(7506,6646,36),20:(7796,6696,98),27:(9150,6400,27),43:(10108,8490,32),44:(10026,8643,32),53:(4608,8530,30),54:(1428,1158,24),66:(8430,7566,39),73:(5988,4482,32),82:(3092,4095,54),83:(5652,5394,43),86:(5112,5820,45),101:(11262,6522,28),103:(11304,6612,50),105:(11410,6776,21)}
def mosaic():
 db=Inventory(kinds=['laminas','lechos','rail','firme'])
 n=356
 for ix,(k,(x,z,r))in enumerate(locations.items()):
  if ix%8==0:sheet=Image.new('RGB',(n*4,(n+22)*2),'#193934')
  img=survey(db,x,z,r,n=n)
  a,b=(ix%4)*n,(ix%8//4)*(n+22)
  sheet.paste(img,(a,b+22))
  ImageDraw.Draw(sheet).text((a+5,b),f'{k}    X{x} Z{z}    radio {r}',font=imgfont(15,True),fill='white')
  sheet.save(U/f'lim{ix//8}.png')
def roots():
 info,ob,_,_,_=escena(A/'relieve03/certified.wrp')
 wood=np.array([n.startswith('dz/plants') and 'phragmites'not in n and 'typha'not in n for n in info['names']])
 m=ob[wood[ob['model']]]
 xy=m['matrix'][:,[9,11]].astype(float)
 sel=cKDTree(xy)
 ids=np.unique(np.concatenate([sel.query_ball_point([x,z],r+21,p=np.inf)for x,z,r in list(locations.values())+[(8148,11281,141),(2025,5273,122)]+[bounds(p,96)for p in zones1]]).astype('i4'))
 q=m[ids]
 np.save(U/'trees.npy',q);np.save(U/'roots.npy',q['matrix'][:,9:].astype(float))
 save(U/'catalogo.json',info['names'])
 print('raíces',len(q))
if __name__=='__main__':
 if not (U/'roots.npy').exists():roots()
 rootpts=np.load(U/'roots.npy')
 mosaic()
