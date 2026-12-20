from biomas import *
from pasarelas import compilador,ff,binhash
oid=16819417
uid=np.flatnonzero(ob['ids']==oid).item()
nombre=ns[ob['model'][uid]]
org=ob['matrix'][uid,9:].astype(float)
sha0='310c171532bd3de3796ee67c71e00e43bcc5ca965477ec6b28c8c79f23807872'
@lru_cache(1)
def prim():
 assert np.array_equal(ob['matrix'][uid,:9].reshape(3,3),np.eye(3)) and reg[ob['model'][uid]]==1
 b=recurso(nombre);assert code(b)==sha0
 md=od.ODOL.from_bytes(b,strict=True)
 assert not md.lod_errors and len(md.lods)==4
 def tri(l):
  q=np.asarray([xyz(s)for s in l.vertices],float)+org
  return q[caras(l)]
 return tri(md.lods[0]),tri(md.lods[-1])
def geo(t):
 return sh.union_all(sh.polygons(t[:,:,::2]))
def escena(dx=0.,dz=0.,x=4796,z=5382,w=118.,step=.11):
 xx=np.arange(x-w/2.,x+w/2.,step)+dx;zz=np.arange(z+w/2.,z-w/2.,-step)+dz
 return np.array(np.meshgrid(xx,zz)).reshape(2,-1).T,len(xx),len(zz)
def capa(t,base,txt,obras=None,nuevo=None,x=4796,z=5382,w=90,step=.082):
 q,u,v=escena(x=x,z=z,w=w,step=step)
 old=Plano(t)
 hh=suelo(q,base);y=old.top(q,.75)
 a,b=prim()
 if nuevo is not None:
  y=np.maximum(y,Plano(nuevo).top(q))
 if obras is not None:hh=np.maximum(hh,Plano(obras).top(q))
 plano=asfaltos()
 c=[0.6,.6,.6]
 ul=(hh-y).reshape(v,u);gx,gz=np.gradient(hh.reshape(v,u),step)
 alfa=np.clip(1.-.7*gx-.49*gz,.63,1.3)[...,None]
 dry=np.clip((ul-.05)/.84,0,1.)[...,None]
 fondo=np.array([188,153,100])*(1.-dry)+dry*np.array([101,130,79])
 col=fondo*alfa
 if obras is not None:
  ng=Plano(obras).top(q)>suelo(q,base)
  col[ng.reshape(v,u)]=alfa[ng.reshape(v,u)]*[190,167,122]
 m=ul<0.;n=y.reshape(v,u)>.752
 col[m]=[(40,104,144)][0];col[m&n]=[62,146,154]
 col*=.59+.40*np.clip((ul+.85)/.9,0,1.)[...,None]
 dr=plano.top(q).reshape(v,u);col[dr>0]=[80,75,67]
 pic=Image.fromarray(col.clip(0,255).astype('B'));d=ImageDraw.Draw(pic)
 def px(p):return (np.array(p)-q[0])*[1/step,-1/step]
 def poly(g,color):
  for m0 in sh.get_parts(g):d.line([tuple(a)for a in px(m0.exterior.coords)],color,1)
 poly(geo(t),(255,212,142))
 if nuevo is not None:poly(geo(nuevo),(255,233,211))
 for i in np.arange(math.floor(q[0,0]/6)*6,q[-1,0]+1,6):
  for j in np.arange(math.floor(q[-1,1]/6)*6,q[0,1]+1,6):
   a,b=px([i,j]);d.ellipse([a-1,b-1,a+1,b+1],'#fcdd9b')
   if (i-4800)%12==0 and (j-5376)%12==0:rotulo(d,a,b,str(int(i))+','+str(int(j)),'#fff59b',10)
 ix=np.flatnonzero(leng(xz-[x,z])<w*.72)
 for j in ix:
  a,b=px(xz[j]);r=1./step
  d.ellipse((a-r,b-r,a+r,b+r),outline='#212f21',width=2)
  d.ellipse((a-r*.35,b-r*.35,a+r*.35,b+r*.35),fill='#212f21')
 pic.save(D/(txt+'.png'))
 grupos,n=ndi.label(m,np.ones((3,3),int));s=np.bincount(grupos.ravel())
 for j in np.argsort(-s[1:])[:8]+1:
  live=q[grupos.ravel()==j]
  print('zona',j,round(s[j]*step**2,3),'m²',live.min(0).round(2),live.max(0).round(2))
def observar():
 a,b=prim()
 print(nombre,'distinta',geo(a).symmetric_difference(geo(b)).area,flush=True)
 print(geo(a).simplify(.03).wkt[:577])
 print('py3d',ff.py if hasattr(ff,'py')else [k for k in ff.__dict__ if k.startswith('p')])
 t=np.load(C/'ht.npy')
 i,j=celda(np.float64(4800),np.float64(5376))
 for d in range(-4,7):
  k=i+d
  print(N-k*6,t[k,j-4:j+6].round(2),'vial',vial[k,j-4:j+6].astype(int).tolist(),'lim',[''.join('X'if m else '.' for m in g[k,j-4:j+6])for g in [hum,campo['apoyos'],rv,campo['navegable'],campo['firme'],vigente()['respeto']]if g[k,j-4:j+6].any()])
 capa(a,t,'boca0')
if __name__=='__main__':observar()
