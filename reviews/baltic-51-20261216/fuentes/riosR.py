from muestras import *
from editaN import fijar,terrenoN
@lru_cache(164)
def compiled(i):
 if i not in familias and i not in range(16828857,16828861) and i not in (16826258,16826259,16820631):return nueva(i)
 n=str(i)+'.npz'
 f=D/'R/geo'/n
 if not f.exists():f=D/'K2/geo'/n
 with np.load(f)as a:return [a[k]for k in a.files]
from suelo51 import h0
from via import calc
def case25():
 seg=[compiled(i)for i in [*c25,16828843,16828857]]
 c,L,r=curso25.series();s=np.linspace(.05,L-.08,621)
 p,b=curso25.line(c,L,r,s);N0=curso25.cv(curso25.un(c(s,1)))
 q=p[:,None,:]+N0[:,None,:]*np.linspace(-2.87,2.87,231)[None,:,None]
 out=dict(largo=float(L),muestras=len(s))
 for k,l in [(0,1),(2,3)]:
  g,w=[np.vstack([v[j]for v in seg])for j in (k,l)]
  h=np.maximum(calc(g,q),alturas(q[:,:,0],q[:,:,1]))
  y=calc(w,q);dep=y-h;wid=(dep>.008).sum(1)*5.74/230
  assert wid.min()>1.75 and dep[:,115].min()>.086
  out['vista' if k==0 else 'contacto']=dict(ancho_m=np.percentile(wid,[0,50,100]).tolist(),prof_min_m=float(dep[:,115].min()),desnivel_maximo_centro_m=float(abs(np.diff(h[:,115])).max()))
 return out
def controls(root):
 fijar()
 c=case25()
 print('25',c,flush=True)
 prior=read(pista/'resumen.json')
 st={}
 for k,(x,z,r,s,b,i)in giros.items():
  side=(r+5)*2.
  t=np.load(pista/(k+'.npy'))
  d0=scene(x,z,side,480,basenueva)
  row=score(k,d0,t)
  assert row==prior[k]['final'] and row['ok'],k
  a=scene(x,z,side,480,compiled,list(extra(x,z,side)))
  post=score(k,a,None)
  channels,isles=frag(x,z,side)
  piezas=[terrenoN(v)for v in familias if len(terrenoN(v)) and len(clipped(terrenoN(v),x,z,side/2))] 
  poly=sh.union_all(sh.polygons(np.vstack(piezas)[:,:,::2]))
  dist=[None if g.is_empty else float(g.distance(poly))for g in (channels,isles)]
  assert all(t0 is None or t0>.001 for t0 in dist),(k,dist)
  real=scene(x,z,side,480,nueva,list(extra(x,z,side)))
  splits=[]
  for w,h in [('w','h'),('u','j')]:
   before=d0[w]>d0[h]+.008;after=a[w]>a[h]+.008;goal=real[w]>real[h]+.008
   num=int(np.sum(after^goal))
   assert num<=9,(k,num)
   ori=ndi.label(before)[0];end=ndi.label(after)[0]
   unitarea=a['step']**2
   pieces=[]
   for j in range(1,int(ori.max())+1):
    u=ori==j;area=u.sum()*unitarea
    if area<.16:continue
    fr=np.bincount(end[u])[1:]*unitarea
    m=float(fr.max(initial=0.))
    pieces.append([round(area,3),round(m,3),int((fr>.18).sum())])
    if (fr>.18).sum()>1 or m<area*.60:print('Atención',k,w,pieces[-1])
   splits.append(dict(delta_pixeles_esperado=num,canales=pieces))
  assert all(q['delta_pixeles_esperado']<=9 for q in splits)
  st[k]=dict(x=x,z=z,radio=r,control_centro=prior[k]['inicial'],diseño_previo=row,diseño=score(k,real,None),medido=post,distancia_canal_isla=dist,antes_y_despues=splits)
  print(k,prior[k]['inicial']['v'][:4],post['v'][:4],dist,flush=True)
 save(root/'rios.json',dict(arroyo25=c,zonas=st))
if __name__=='__main__':controls(D/sys.argv[1])
