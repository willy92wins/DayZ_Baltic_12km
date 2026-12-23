"""Vistas técnicas a partir de ODOL, con referencias locales. Nunca sustituye a la captura en DayZ."""
from texturas_v import *
import ctypes as C
from PIL import Image,ImageDraw,ImageFont
i,f,p=C.c_int,C.c_float,C.c_void_p
pintar=C.CDLL(str(T/'lente_estatica.dll')).pintar
pintar.argtypes=[i,i,f,p,i,p,i,p,i,p];pintar.restype=None
class Tx(C.Structure):
 _fields_=[('ancho',i),('alto',i),('modo',i),('res',i),('datos',p)]
def local(k,p):
 r=REG[k];return engine((A(p)-A(r['origen']))@A(r['matrix'][:9]).reshape(3,3).T)
def world(k,p):
 r=REG[k];return engine(p)@A(r['matrix'][:9]).reshape(3,3)+A(r['origen'])
class Visor:
 def __init__(self,k,abierto=True,ter=True,anterior=False,externo=None):
  self.k=k;self.M={};self.rgb=[];self.tx=[];self.pts=[];self.F=[];self.n=0;self.a=abierto
  self.externo=externo
  m=externo[0] if externo else modelo_k(k)
  self.add(m,np.eye(3),np.zeros(3),True)
  for n,obj,pos,R in hijos(m.lods[0]):self.add(obj,R,pos,False)
  if ter:
   self.base()
   if k=='AL01':
    a=read(E/'bidones.json');b=next(r for r in a['medidas']if r['id']==19406069)
    base=A(REG[k]['matrix'][:9]).reshape(3,3)
    w=b['antes' if anterior else 'despues']
    R=A(w[:9]).reshape(3,3)@base.T
    self.add(modelo(DZ/a['modelo']),R,engine(local(k,w[9:])),False)
  self.fin()
 def fin(self):
  self.tris=np.ascontiguousarray(np.vstack(self.F),np.int32)
  self.q=np.ascontiguousarray(np.vstack(self.pts),np.float32)
  self.tex=(Tx*len(self.tx))(*self.tx)
 def textura(self,nm):
  path=mat(nm)
  if path in self.M:return self.M[path]
  if self.externo and path.startswith(self.externo[1].name+'/'):
   raiz_t=self.externo[1];fn=raiz_t.parent/path
   assert fn.resolve().is_relative_to(raiz_t) and fn.is_file()
  else:fn=real(nm,self.k)
  if fn:
   im=Image.open(rgba(fn)).convert('RGBA')
   if max(im.size)>2048:im.thumbnail((2048,2048),Image.Resampling.LANCZOS)
   img=np.ascontiguousarray(im,dtype='uint8')
  else:img=np.array([[[112,106,99,255]]],np.uint8)
  kind=2 if ('glass' in path or 'sklo' in path or 'vidrio' in path or 'okno'in path)else 1 if path.endswith('_ca.paa')else 0
  self.rgb.append(img);self.tx.append(Tx(img.shape[1],img.shape[0],kind,0,img.ctypes.data));x=len(self.tx)-1;self.M[path]=x
  return x
 def add(self,m,R,pos,es):
  l=m.lods[0];v=engine(puntos(m,l)@R+pos);nn=-engine(A([vec(q)for q in l.normals])@R)
  coords=A(l.uv_sets[0].uv_data).reshape(-1,2)
  if len(coords)==1:coords=np.tile(coords,(len(v),1))
  assert len(v)==len(nn)==len(coords)
  if es and self.a:
   sel={s.name:s for s in l.named_selections}
   for j,(an,ax)in enumerate(zip(m.animations.classes,m.animations.axis_data[0]))if self.externo or registro(self.k)['puertas']else ():
    name=an.anim_name.lower()
    s=sel[name];vids=np.unique([idx for n in s.selected_faces for idx in l.faces[n].vertex_indices])
    q=self.a if isinstance(self.a,float)else 1.
    v[vids]=transform(v[vids],an,tuple(vec(z)for z in ax),q)
    if an.anim_type==0:nn[vids]=engine(engine(nn[vids])@rot(math.degrees(an.angle1)*q))
  self.pts.append(np.column_stack((v,coords,nn)))
  mm=np.empty(len(l.faces),dtype=np.int32);mm.fill(-1)
  steps=np.cumsum([0]+[(10 if len(f.vertex_indices)==4 else 8)for f in l.faces])
  for s in l.sections:
   ix=s.texture_index
   if ix<0:continue
   nm=l.textures[ix]
   if not nm:continue
   u,w=np.searchsorted(steps,[s.face_lower,s.face_upper]if s.short_indices else[np.int64(s.face_lower)//2,np.int64(s.face_upper)//2])
   assert u<w and w<=len(l.faces)
   mm[u:w]=self.textura(nm)
  tri=[]
  for j,face in enumerate(l.faces):
   if mm[j]<0:continue
   a=face.vertex_indices
   for b in range(1,len(a)-1):tri.append([self.n+a[0],self.n+a[b],self.n+a[b+1],int(mm[j])])
  if tri:self.F.append(A(tri))
  self.n+=len(v)
 def base(self):
  tx=self.textura('dz/structures_bliss/underground/terrain/data/en_soil_co.paa')
  # Vértices, diagonales y cotas de los triángulos del WRP original. Sin recrear su vegetación.
  steps=13;x0,z0=REG[self.k]['origen'][::2];a,b=int(x0/6),2047-int(z0/6)
  rows=[];h=terreno()
  for i in range(b-6,b+7):
   for j in range(a-6,a+7):
    x,y,z=local(self.k,[j*6,h[i,j],(2047-i)*6])
    rows.append([x,y,z,x*.33,y*.33,0,0,1.])
  p=A(rows);f=[]
  for i in range(steps-1):
   for j in range(steps-1):
    a=self.n+i*steps+j;f.extend([(a,a+1,a+steps+1,tx),(a,a+steps+1,a+steps,tx)])
  self.pts.append(p);self.F.append(A(f));self.n+=len(p)
 def foto(self,eye,objetivo,ang=80,w=1040,h=620):
  eye=A(eye);look=unit(A(objetivo)-eye);u=unit(np.cross(look,[0,0,1.]));v=np.cross(u,look)
  q=self.q.copy();q[:,:3]=(q[:,:3]-eye)@np.column_stack((u,v,look))
  assert np.isfinite(q).all() and np.abs(q).max()<2e5
  dst=np.zeros((h,w,3),np.uint8)
  pintar(w,h,.5*w/math.tan(ang*pi/360),q.ctypes.data,len(q),self.tris.ctypes.data,len(self.tris),self.tex,len(self.tx),dst.ctypes.data)
  return Image.fromarray(dst)
def pintar_k(k,cams,dir,ancho=1030,alto=625,open=True):
 vis=Visor(k,open)
 dir.mkdir(exist_ok=True,parents=True)
 for name,datos in cams.items():
  pic=vis.foto(*datos,w=ancho,h=alto);pic.save(dir/(k+'-'+name+'.jpg'),quality=92,subsampling=0)
 print(k,len(cams),'vistas de',len(vis.tris),'triángulos',flush=True)
if __name__=='__main__':
 cams=read(F/'camaras.json')
 for k in (sys.argv[1:]or KS):
  pintar_k(k,cams[k],RES/'taller'/V[k])
  modelo.cache_clear()
