"""Lectura espacial. La red de referencia se contrasta después con las caras reales del WRP."""
from kingisepp import *
from PIL import Image,ImageDraw,ImageFont
import territorio as tt
@lru_cache(None)
def carto():
 p=tt.plano()
 return p[1]
@lru_cache(None)
def arbolado():
 a=tt.flora();n=read(DAT/'nombres.json')
 assert all(n[i]==u['modelo']for i,u in a.items())
 return a
@lru_cache(None)
def recorte():
 obs=np.load(DAT/'vecinos.npy',allow_pickle=False);ns=read(DAT/'nombres.json')
 f=arbolado();v=[]
 for o in obs:
  j=o['model'];m=o['matrix'].astype(float);x,z=m[9::2];a=f.get(j)
  if a:
   x,h,z=m[9:]-np.asarray(a['centro'])@m[:9].reshape(3,3)
  v.append(dict(id=int(o['ids']),modelo=int(j),nombre=ns[j],m=m,raiz=np.array([x,z]),flora=bool(a),radio=a['radio']*np.linalg.norm(m[:3])if a else 0,copa=a['copa']*np.linalg.norm(m[:3])if a else 0))
 return v
def entorno(p,r=130):
 return [o for o in recorte()if np.linalg.norm(o['raiz']-p)<r]
def vista(p,r,k,name,formas=()):
 x,z=p
 w,h=round(2*r[0]*k),round(2*r[1]*k)
 uu=np.array(np.meshgrid(x+(np.arange(w)-w*.5)/k,z-(np.arange(h)-h*.5)/k)).transpose(1,2,0)
 alt=cota(uu);v,u=np.gradient(alt)
 lum=np.clip(197-180*(u-v)*k+12*(alt-cota(p)),95,245)
 b=np.stack([lum*.974,lum,lum*.874],2).astype('u1')
 b[(alt%.25<.004*k)&(alt>0)]=[151,161,136]
 b[alt<.05]=[93,150,178]
 im=Image.fromarray(b)
 ctx=ImageDraw.Draw(im,'RGBA')
 def xy(q):return (round(w/2+(q[0]-x)*k),round(h/2-(q[1]-z)*k))
 def punto(q,d,c,an=None):
  i,j=xy(q);t=max(1,d*k)
  ctx.ellipse((i-t,j-t,i+t,j+t),fill=c,outline=an)
 def linea(q,c,d):ctx.line([xy(v)for v in q],c,width=max(1,round(d*k)),joint='curve')
 def cerca(q):return sh.box(x-r[0]-10,z-r[1]-10,x+r[0]+10,z+r[1]+10).intersects(sh.LineString(q))
 font=ImageFont.truetype('C:/Windows/Fonts/consola.ttf',13)
 for n,d,c in [('carreteras',5,(111,108,97,225)),('principales',7,(113,102,98,195)),('pistas',3.3,(205,173,104,235)),('caminos',2.4,(186,125,62,220)),('tren',4,(59,61,65,215))]:
  for q in carto()[n]:
   if len(q)<2 or not cerca(q):continue
   linea(q,c,d);linea(q,(249,229,177,200),.18)
 for o in entorno(p,np.linalg.norm(r)+20):
  q=o['raiz']
  if o['flora']:
   punto(q,max(.3,o['copa']),(35,90,54,38))
   punto(q,max(.25,o['radio']),(28,86,52,237))
  else:
   n=o['nombre'];punto(q,.42,(35,61,157,221)if 'rail'in n else(206,65,40,246))
 for puntos,relleno,borde in formas:
  ctx.polygon([xy(v)for v in puntos],fill=relleno,outline=borde,width=2)
 for g in HITOS.values():
  punto(g,1.,'#e8c62c','#2d1f36')
 for t in (0,1):
  a0=xy(p)[t];intervalo=10 if k>=5 else 50
  for i0 in range(int(p[t]-r[t])//intervalo,int(p[t]+r[t])//intervalo+1):
   n=i0*intervalo
   if t==0:
    i,j=xy((n,p[1]));ctx.line((i,0,i,h),(20,21,24,35));ctx.text((i+2,4),str(n),'#211e36',font=font,stroke_width=1,stroke_fill='#e4e6d9')
   else:
    i,j=xy((p[0],n));ctx.line((0,j,w,j),(20,21,24,35));ctx.text((2,j-15),str(n),'#211e36',font=font,stroke_width=1,stroke_fill='#e4e6d9')
 im.save(Z/(name+'.png'))
def main():
 print('Registros',len(recorte()))
 for ref,p in HITOS.items():
  g=entorno(p,92)
  print(ref,len(g),collections.Counter(o['nombre'].split('/')[-1][:36] for o in g if not o['flora']).most_common(25))
  print('Verde a 22 m',[(o['id'],o['raiz'].round(1).tolist(),round(o['copa'],1))for o in g if o['flora']and np.linalg.norm(o['raiz']-p)<22][:16])
  vista(p,(81.,66.),8,ref)
 vista((3800,6860),(310.,170.),2.2,'paraje')
if __name__=='__main__':main()
