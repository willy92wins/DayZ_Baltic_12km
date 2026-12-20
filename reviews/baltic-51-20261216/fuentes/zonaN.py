from muestras import *
from via import calc
areaN={'HORM':(5638.1,5415.0,12.4,1.08,.245,16832289),'ZHEL':(1431.77,1154.55,5.98,.93,.201,16830688),'SABA':(5973.,4486.2,9.7,.91,.26,16827273),'SUYDA':(8431.,7558.,12.58,.87,.257,19400239),'TIGB':(11457.,6826.9,10.36,1.,.276,19395337)}
def sitio(k,st=.07):
 x,z,r,s,b,i=areaN[k]
 size=2*(r+4.65);n=round(size/st)
 d=scene(x,z,size,n,compiled,list(extra(x,z,size)))
 return d
def stats(k):
 x,z,r,s,b,i=areaN[k];ids=grupos[k]
 print(k,meseta(k),[(j,len(overlay(j)))for j in ids if len(overlay(j))])
 d=sitio(k,.081)
 near=np.hypot(d['x']-x,d['z']-z)<r
 print('ocupacion',[(j,round(float(q[near].mean()),2))for j,q in belts(d).items()if q[near].any()])
 for v in frag(x,z,2*r):
  if not v.is_empty:print('limite',np.round(v.bounds,2).tolist())
 for W,H in [('w','h'),('u','j')]:
  wet=d[W]>d[H]+.008
  print(W,peaks(d,wet,[x,z],r,1.06)[0][:4],moderno.sizes(wet,d['step'])[:2])
 if k!='TIGB':
  for j in grupos[k]:
   m=py.P3D(io.BytesIO(src51(j).read_bytes()))
   geo=m.lods[-3];base=max([int(k[9:])for k in geo.selections if k.lower().startswith('component')],default=0)
   print(j,'geo',base,'presupuesto',4092-base-len(overlay(j)),np.round(pos(j),2).tolist())
if __name__=='__main__':
 aplicar()
 for k in areaN:stats(k)
