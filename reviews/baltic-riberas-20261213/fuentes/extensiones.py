from limites import *
from scipy.interpolate import PchipInterpolator
from shapely import constrained_delaunay_triangles as triang
# Endpoints are surveyed shore pieces. Coordinates are world X,Z in metres. Only missing patches are authored.
# Pair of parent pieces, anchor line, polygon, contour levels at the upstream and downstream sockets.
links={
 5:(16819847,16826260,[(5894,1202),(5895,1210),(5898,1217),(5898,1224)],[(5886,1206),(5904,1206),(5904,1218),(5900,1225),(5888,1225),(5885,1215)],(2.725,2.214)),
 17:(16820633,16820630,[(7500,6636),(7501,6641),(7506,6645),(7511,6649),(7512,6655)],[(7494,6642),(7506,6642),(7506,6636),(7516,6640),(7520,6648),(7506,6648),(7506,6654),(7495,6652)],(9.45,7.2)),
 43:(16822626,16831541,[(10114,8500),(10111,8494),(10106,8488),(10104,8482)],[(10096,8502),(10110,8502),(10110,8490),(10119,8490),(10110.5,8483),(10098,8483)],(1.40,1.44999)),
 44:(16822583,16831544,[(10026,8650),(10026,8644),(10028,8638),(10030,8637)],[(10020,8646),(10032,8646),(10033,8641),(10025.5,8633),(10018,8643)],(1.4,1.44999)),
 53:(16819271,16819306,[(4602,8543),(4606,8538),(4609,8532),(4613,8525),(4619,8517)],[(4596,8538),(4608,8538),(4608,8542),(4615,8538),(4624,8527),(4626,8520),(4614,8520),(4614,8515),(4604,8517),(4597,8528)],(2.75,3.0)),
 101:(16823924,16831516,[(11255,6497),(11258,6502),(11262,6512),(11262,6518),(11262,6525),(11262,6531)],[(11256,6516),(11268,6516),(11268,6524),(11264,6529.8),(11260,6531),(11255,6526)],(1.65,1.44999)),
 102:(16824012,16831530,[(11304,6600),(11302,6594),(11301,6587),(11294,6582)],[(11298,6594),(11310,6594),(11305,6580),(11301,6576),(11295,6577),(11295,6586),(11291,6591),(11293,6597),(11298,6602)],(1.65,1.44999)),
 103:(16824012,19397774,[(11304,6600),(11309,6607),(11313,6616),(11315,6624),(11311,6633),(11310,6642),(11310,6651)],[(11298,6606),(11304,6606),(11304,6612),(11316,6612),(11316,6606),(11310,6606),(11310,6600),(11319,6606),(11324,6623),(11317,6643),(11315,6648),(11314,6654),(11313,6658),(11307,6658),(11306,6654),(11305,6648),(11302,6633),(11302,6621),(11298,6614)],(1.65,1.45)),
 81:(16818683,16831017,[(3050,4092),(3056,4092),(3060,4092),(3068,4092)],[(3054,4086),(3065,4086),(3069,4092),(3067,4096),(3061,4101),(3054,4100)],(7.4,7.06)),
 82:(16818703,16831015,[(3114,4092),(3109,4096),(3098,4098),(3087,4098),(3076,4098)],[(3108,4086),(3108,4098),(3117,4098),(3113,4104),(3096,4107),(3081,4105),(3075,4100),(3076,4096),(3085,4090),(3100,4088)],(7.4,7.06)),
 84:(16818731,16831014,[(3124,4092),(3130,4096),(3132,4102),(3132,4107)],[(3120,4098),(3132,4098),(3132,4088),(3140,4092),(3138,4104),(3134,4107),(3130,4108),(3121,4104)],(7.4,6.79)),
 20:(16820890,16831821,[(7803,6678),(7792,6679),(7782,6682),(7770,6680),(7758,6677),(7742,6679),(7730,6678),(7717,6678)],[(7794,6672),(7794,6678),(7788,6678),(7788,6684),(7802,6684),(7800,6692),(7776,6694),(7757,6688),(7720,6688),(7718.9,6682),(7718.9,6674),(7724,6667),(7757,6667),(7781,6669),(7794,6666)],(3.975,3.6)),
 24:(16820980,16820890,[(7882,6714),(7872,6711),(7860,6705),(7846,6703),(7836,6701),(7830,6693),(7824,6686),(7812,6678)],[(7872,6708),(7872,6720),(7858,6718),(7840,6711),(7824,6696),(7809,6690),(7824,6690),(7824,6678),(7818,6678),(7818,6672),(7831,6672),(7846,6686),(7863,6696),(7886,6708)],(3.975,3.975))
}
# Correspondence between solution parts and bounding boxes of the survey.
def site(i):return {24:20,81:82,84:82,102:103}.get(i,i)
def axis(i,side=.6):
 points=np.array(links[i][2],float)
 st=np.r_[0,np.cumsum(np.linalg.norm(np.diff(points,axis=0),axis=1))]
 return PchipInterpolator(st,points)(np.linspace(0,st[-1],1+int(st[-1]/side)))
def append(db,n):
 a,b,path,ring,level=links[n]
 x,z,r=locations[site(n)]
 t,idx=db.local('laminas',x,z,r+20,True)
 ta=area(flat(t[idx==a]));tb=area(flat(t[idx==b]))
 d=Polygon(ring)
 assert d.is_valid
 raw=d.difference(join(sh.polygons(flat(t)[:,:,::2])))
 p=components(raw)[0]
 assert p.distance(ta)<.002 and p.distance(tb)<.002,(n,p.distance(ta),p.distance(tb))
 # Break large patches into small planar facets. Preserve old contact and grading at both ends.
 cells=[]
 for x1 in range(int(p.bounds[0]//3)*3,int(p.bounds[2])+1,3):
  for z1 in range(int(p.bounds[1]//3)*3,int(p.bounds[3])+1,3):
   q=sh.box(x1,z1,x1+3,z1+3).intersection(p)
   for poly in sh.get_parts(q):
    if poly.area>1e-6:
     for sub in sh.get_parts(triang(poly.simplify(.00002))):
      if sub.area>1e-6:cells.append(sh.get_coordinates(sub)[:3])
 cells=np.array(cells);coords=cells.reshape(-1,2)
 points=sh.points(coords)
 da=sh.distance(points,ta);dd=sh.distance(points,tb)
 # Keep the ramp away from the curled end of an existing streambed.
 if n in [43,44,101,102,81,82,84]:dd=np.maximum(0,dd-1.6)
 if n==103:dd=np.where(coords[:,1]>=6647.5,0.,np.maximum(0,dd-1.0))
 alpha=da/np.maximum(da+dd,.000001)
 y=level[0]+alpha*(level[1]-level[0])
 if n==5:
  cc=np.clip(coords[:,0],5889,5899)
  w=lamina(t[idx==b],np.c_[cc,np.full(len(cc),1224.)])
  # Enter the lateral apron from the east and keep a shallow riffle above its fully buried foot.
  # The two surveyed end levels stay fixed.
  h2=np.where(w>0,w,level[1])
  fraction=np.clip((coords[:,1]-1206.)/12.,0,1)
  y=np.where(coords[:,1]<=1218,2.725-.046*fraction,h2+(2.679-h2)*np.minimum(1,dd/3.6))
  y[dd<.0002]=h2[dd<.0002]
 # A sub-mm overlap removes round-off at non-grid contact lines of the compiled models.
 if n not in [17,53,24]:
  seam=(sh.distance(points,tb)<.0001)
  nearpt=sh.get_coordinates(sh.get_point(sh.shortest_line(points[seam],tb.buffer(-.002)),1))
  diff=nearpt-coords[seam];d1=np.linalg.norm(diff,axis=1)
  # The wet edge of the bevel coincides with the existing stream contact plane.
  # Submerge that edge by 4 mm over the join, blending back to the original level.
  if n in [43,44,81,82,84,101,102]:
   y+=.004*np.maximum(0,1-sh.distance(points,tb)/1.5)
  coords[seam]+=(.0004 if n==5 else .00008)*diff/np.maximum(.00001,d1[:,None])
 if n==103:
  # At the downstream tile the original contact plane starts behind the visual ramp.
  choose=coords[:,1]>6656.8197
  coords[choose,1]+=.00010
 out=np.c_[coords[:,0],y,coords[:,1]].reshape(-1,3,3)
 return flat(out)
class Plan:
 def __init__(self,db,chosen):
  self.db=db;self.parts={};self.patches={}
  for n in chosen:
   t=append(db,n)
   k=links[n][0]
   self.parts[n]=t
   self.patches.setdefault(k,[]).append(t)
  # The two unlined diagonal banks at Oredezh have a vertex in common with the dry sill.
  # Each adjacent quadrant carries only shallow water. Keep all existing levels and faces.
  extra=[]
  for x,z,yy in [(9144.,6402.,2.40),(9156.,6390.,2.40)]:
   q=np.array([[x,yy,z+6],[x+6,yy,z+6],[x,yy,z],[x+6,yy,z]])
   extra.extend(q[[[0,1,3],[0,2,3]]])
  self.patches[16821867]=[np.array(extra)]
  if 101 in chosen:
   for x,z in [(11250.,6504.),(11262.,6492.)]:
    y=1.65
    self.patches[16823924].append(np.array([[x,y,z+6],[x+6,y,z+6],[x,y,z],[x+6,y,z]])[[[0,1,3],[0,2,3]]])
  # One row of buried shelf gives the bank room to cross diagonal cells at a shallow angle.
  for x,z,r,level,hosts in [(2040,5280,75,2.45,[19399362,19399363,16817946]),(8154,11292,105,1.65,[16821214,16821215,16821255,16821256])]:
   t,ii=db.local('laminas',x,z,r+22,True)
   core=area(t[np.isin(ii,hosts)])
   existing=area(t)
   for xx in range(x-r//6*6,x+r,6):
    for zz in range(z-r//6*6,z+r,6):
     tile=sh.box(xx,zz,xx+6,zz+6)
     if tile.distance(core)>.0001 or tile.intersection(existing).area>1e-8:continue
     vertices=np.array([[xx,level,zz+6],[xx+6,level,zz+6],[xx,level,zz],[xx+6,level,zz]])
     sel=where(vertices[:,0],vertices[:,2])
     if np.min(g0[sel])<level+.052 or (fixed['intacto'][sel]).any():continue
     if np.min(g0[sel])>level+1.93:continue
     own=min(hosts,key=lambda k:np.linalg.norm(fijos[fijos['ids']==k]['matrix'][0,[9,11]]-[xx+3,zz+3]))
     self.patches.setdefault(own,[]).append(vertices[[[0,1,3],[0,2,3]]])
 def patched(self,vis=False):
  source=Visual('vista') if vis else self.db
  extra={}
  for k,sub in self.patches.items():
   t,i,_=source.db['laminas']
   old=t[i==k]
   assert len(old)
   extra[k]=np.concatenate([old]+sub)
  return Visual('vista' if vis else 'contacto',extra)
if __name__=='__main__':
 db=Visual('contacto')
 for n in links:
  try:
   t=append(db,n);k=links[n][0];q=db.db['laminas'];old=q[0][q[1]==k]
   print(n,len(t),round(area(t).area,1),round(area(t).intersection(area(old)).area,5),np.round((area(old).distance(area(t))),5))
  except Exception as e:print(n,type(e).__name__,e)
