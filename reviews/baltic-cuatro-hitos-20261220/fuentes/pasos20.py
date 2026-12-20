from cuatro import *
import pasos_k as pkc
from barrio20 import *
from PIL import Image,ImageDraw,ImageFont
DIR=Z/os.environ.get('BALTIC_SECTOR','terrenos05')
RE=read(DIR/'registro.json')
if (DIR/'sustituciones.json').is_file():RE+=read(DIR/'sustituciones.json')
@lru_cache(None)
def suelo_final():
 s=read(DIR/'wrp.json')
 h=alturas()[0];assert s['alturas']==code(h.tobytes())
 return h
def plano_obra(l,q):
 v=q[...,::2];a=l.inv(v);return np.concatenate([a,(q[...,1:2]-l.y)],axis=-1)
@lru_cache(None)
def obra(l):
 geo=[];via=[];nom=[];vnombre=[]
 for r in RE:
  if r['zona']!=l.n:continue
  s=forma(r['nombre']);m=r['matrix']
  assert s.sha==r['sha']
  for t,out,names in [('G',geo,nom),('W',via,vnombre)]:
   if t not in s.f:continue
   v=plano_obra(l,s.mundo(m,t));q=v[s.f[t]]
   out.extend(q);names.extend([r['ref']]*len(q))
 if l.n in ('Q','U','D'):
  from banqueta20 import herencia
  for n,m,s in herencia(l):
   for t,out,names in [('G',geo,nom),('W',via,vnombre)]:
    if t not in s.f:continue
    q=plano_obra(l,s.mundo(m,t))[s.f[t]]
    out.extend(q);names.extend([n]*len(q))
 return np.array(geo),nom,np.array(via),np.array(vnombre)
def mapa(l,z,dx,dz,rango,salida):
 q,n,_,_=obra(l)
 # Sección de las colisiones a la altura de paso. El eje +Z de cada pieza queda arriba.
 c=560;w=c/(2*rango)
 def punto(v):return (round(c/2+(v[0]-dx)*w),round(c/2-(v[1]-dz)*w))
 im=Image.new('RGB',(c,c),'#e9ebdd');p=ImageDraw.Draw(im);f=ImageFont.truetype('C:/Windows/Fonts/consolab.ttf',13)
 for x in range(-48,49):
  if x%2:continue
  a,b=punto([x,x]);p.line([a,0,a,c],fill='#cccfca');p.line([0,b,c,b],fill='#cccfca')
  p.text([a,c-15],str(x),fill='black',font=f);p.text([1,b],str(x),fill='black',font=f)
 for j,t in enumerate(q):
  parte=pkc.recortar(pkc.recortar(list(t),z,1),z+.29,-1)
  if len(parte)<2:continue
  puntos=[punto(v)for v in parte];color='#ab491d'if n[j].startswith('Entorno')else'#224733'
  if len(parte)>2:p.polygon(puntos,fill=color,outline=color)
  else:p.line(puntos,fill=color)
 p.text([4,1],l.n+' '+str(z),fill='#c64019',font=f)
 im.save(DAT/('c'+salida+'.png'))
def recorrido(l,cam,et,radio=.52,niv=.99,ds=.065):
 puntos=pkc.muestra(cam,ds)
 geo,nom,via,nv=obra(l);z=cot(l.w(puntos),suelo_final())-l.y
 if len(via):
  ok=(via[:,:,2].max(1)<niv)
  if sum(ok):z=np.maximum(z,np.concatenate([pkc.pisada(via[ok],p)for p in np.array_split(puntos,1+len(puntos)//150)]))
 margen,elem=pkc.vecino(geo,nom,puntos,z,radio)
 torso,obstaculo=pkc.vecino(geo,nom,puntos,z+.168,radio) if min(margen)<.41 else (margen,elem)
 jt=int(np.argmin(torso))
 delta=abs(np.diff(z));d=np.linalg.norm(np.diff(puntos,axis=0),axis=1);i=np.argmin(margen);j=np.argmax(delta)
 print(l.n,et,round(margen[i],3),elem[i],puntos[i].round(2).tolist(),round(delta[j],3),puntos[j].round(2).tolist(),flush=True)
 return dict(lugar=l.n,prueba=et,camino=cam,muestras=len(puntos),radio=margen[i],medido_hasta=radio,limitante=elem[i],torso=torso[jt],tope_torso=obstaculo[jt],punto=puntos[i].round(3),cambio=delta[j],salto=puntos[j].round(3),longitud=d.sum(),alturas=[z.min(),z.max()])
if __name__=='__main__':
 for l,z,x,t,r in [(K,1.3,0,-13,15),(M,1.2,0,1,21),(S,1.3,0,-1,10),(G,1.3,0,0,9),(A,1.44,0,-2,12),(V,1.35,-4,-1,13)]:mapa(l,z,x,t,r,l.n)
