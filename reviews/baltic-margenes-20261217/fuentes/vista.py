from sectores import *
from PIL import Image
def ojo(k,fov=83.,elev=1.48):
 v=cam[k];A=np.array(v['feet'])+[0.,elev,0.];B=np.array(v['target'])
 def unit(v):return v/np.linalg.norm(v)
 f=unit(B-A);r=unit(np.cross([0.,1.,0.],f));up=np.cross(f,r)
 rotation=np.stack((r,-up,f),axis=1);ff=800./np.tan(np.deg2rad(fov*.5))
 return A,rotation,ff
def project(k,points,fov=83.,elev=1.48,dx=0.,dy=0.):
 eye,rot,ff=ojo(k,fov,elev)
 p=(points-eye)@rot
 return np.c_[p[:,:2]*(ff/np.maximum(p[:,2:],.01))+[800.+dx,450.+dy],p[:,2]]
def ray(k,d,pix,fov=83.,elev=1.48,dx=0.,dy=0.,groundonly=False,maxdist=35.):
 A,rot,ff=ojo(k,fov,elev)
 direction=np.c_[(np.asarray(pix)-[800.+dx,450.+dy])/ff,np.ones(len(pix))]@rot.T
 surf=d['h'] if groundonly else np.maximum(d['w'],d['h'])
 # Para no intersecar las paredes más allá del recorte, usar solo lecturas dentro de la imagen de cotas.
 def below(idx,y):
  X,Y,Z=(A+direction[idx]*y[:,None]).T
  good=(abs(X-d['x'])<d['st']*(d['n']-1)*.5)&(abs(Z-d['z'])<d['st']*(d['n']-1)*.5)
  return good&(Y<=tomar(d,surf,X,Z))
 hit=np.full(len(pix),maxdist+1.)
 inc=.135
 for y in np.arange(.18,maxdist,inc):
  ix=np.flatnonzero(hit>maxdist)
  if not len(ix):break
  hit[ix[below(ix,np.full(len(ix),y))]]=y
 ix=np.flatnonzero(hit<=maxdist)
 for j in range(8):
  step=inc*.5**(j+1);hit[ix[below(ix,hit[ix]-step)]]-=step
 pos=A+direction*hit[:,None]
 pos[hit>maxdist]=np.nan
 return pos
@lru_cache(3)
def vista(k,L=43.,N=771):
 return mesa(*cuadro(k,L),N,False)
@lru_cache(4)
def foto(k):
 p=O/'Baltic-Riberas51-Fotos'/cam[k]['file']
 assert sha(p)==cam[k]['sha']
 return np.asarray(Image.open(p).convert('RGB')).astype('f')/255.
def datos(k,pix,fov=83.,elev=1.48,dx=0.,dy=0.):
 d=vista(k);P=ray(k,d,pix,fov,elev,dx,dy)
 X,Y,Z=P.T
 def field(t,order=1):return tomar(d,t,X,Z,order)
 tierra=field('terra');b=field('g');key=field('m',0);typ=field('tipo',0)
 m=field('h');d0=field('dist');water=field('w')
 for j,r in enumerate(P):
  if not np.isfinite(r[1]):continue
  t='agua' if water[j]>m[j] else (str(key[j])+' '+kinds[typ[j]] if b[j]>tierra[j] else 'suelo')
  print(k,('%4d %3d'%tuple(pix[j])),('%.2f %.2f y%.2f'%(r[0],r[2],r[1])),t,('h%+.2f d%.2f'%(max(-9,b[j]-tierra[j]),d0[j])))
puntos={
 'ZS':[(781,387),(940,416),(1050,361),(1130,468),(1191,372),(1254,378),(1270,389),(1296,403),(1304,417),(1325,434),(1278,455),(1393,394),(1002,464),(580,317)],
 'ZPUNTA':[(360,398),(424,403),(548,400),(577,423),(625,409),(620,449),(997,435),(1030,459)],
 'ZALTO':[(816,348),(884,351),(953,367),(1110,404),(1169,421),(1206,487),(1216,512),(1246,469),(1350,512),(791,279),(900,285)],
 'ZT':[(184,414),(466,290),(517,364),(610,357),(379,469),(599,413)],
 'SABA':[(795,447),(957,391),(1064,444),(1209,454),(1334,423),(1420,390),(1422,450),(1500,424),(1540,428),(1452,483),(1483,517),(1014,471),(552,400)],
 'TI':[(140,573),(323,582),(398,571),(489,563),(618,541),(436,297)],
 'KR':[(613,755),(711,783),(845,706),(863,737),(926,767),(687,394),(282,340)],
 'TO':[(390,644),(445,522),(595,526),(796,547)],
 'VR2':[(830,310),(970,347),(1034,487),(1070,413),(1260,333),(1298,502),(921,650),(1130,770),(659,307),(864,59)],
 'MGC':[(811,503),(249,329),(1156,526)],
}
if __name__=='__main__':
 for k in sys.argv[1:]:datos(k,puntos[k])
