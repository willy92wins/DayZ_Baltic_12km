"""Conservar los registros y el mobiliario. Reasentar con las mismas reglas de la población."""
from cotas_hitos import *
from territorio import flora
from plano_apoyo import planta
@lru_cache(1)
def recursos():
 model=read(REG.parents[1]/'datos/modelos.json')
 d={q['path']:q for q in model.values()if 'centro' in q}
 for q in flora().values():
  if q['modelo'] in d:assert q['sha']==d[q['modelo']]['sha']
  else:d[q['modelo']]=q
 return d
def pie(q):
 y=recursos()[q['path']]
 assert catalogo()[q['path']]['sha']==y['sha']
 m=q['m']
 return (m[9:]-np.array(y['centro'])@m[:9].reshape(3,3))[[0,2,1]]
def origin(q,ma):
 t=instancia(q['path'],q['tipo'],q['id'],np.array(ma,dtype='<f4'))
 assert t['ref']==q['ref']
 return t
def inc(g,dx,dz):
 e=matriz(g)
 x=e[0]+[0.,dx,0.];z=e[2]+[0.,dz,0.]
 x/=np.linalg.norm(x)
 y=np.cross(z,x);y/=np.linalg.norm(y)
 return np.stack([x,y,np.cross(x,y)])
def situar_mueble(q,ter,df):
 s=q['ref'];r=recursos()[q['path']];m=q['m']
 u=pie(q);p=u[:2]+df
 a=math.degrees(math.atan2(m[2],m[0]))
 if q['tipo']=='cerca':
  w=max(abs(pt[0]) for pt in r['puntos'])
  y1,y2=coords(ter,[p-w*rot(a)[0],p+w*rot(a)[0]])
  dx=(y2-y1)/(2*w)
  R=inc(a,dx,0.)*math.hypot(1.,dx)
  y=(y1+y2)*.5-.023
 elif q['tipo']=='anexo':
  R=matriz(a)
  y=float(np.mean(coords(ter,linea(translate(q['vis'],*df).exterior,.25))))
 else:
  f=linea(q['vis'].exterior,.19)
  yy=coords(ter,f+df)
  local=(f-u[:2])@rot(a).T
  w=np.linalg.lstsq(np.c_[local,np.ones(len(f))],yy,rcond=None)[0]
  assert np.linalg.norm(w[:2])<.15,(s,w)
  y=np.quantile(yy-local@w[:2],.27)-.014
  R=inc(a,*w[:2])
 pivot=np.array([p[0],y,p[1]])+np.array(r['centro'])@R
 if np.max(np.abs(df))==0. and np.max(abs(m-np.r_[R.ravel(),pivot]))<.001:return q
 obj=origin(q,np.r_[R.ravel(),pivot])
 assert np.linalg.norm(pie(obj)[:2]-p)<.0008
 return obj
def dest(k):
 if k=='B01':
  return {'B-ed21':(-1.19,5.13),'B-c4':(12.12,.8),'B-cer29-0':(4.65,14.05),'B-cer29-1':(4.65,14.05),**{'B-cer28-'+str(j):(.1,10.05)for j in range(5)}}
 if k=='U01':
  return {'U-a4':(-3.87,-2.03),'U-a12':(-3.8,11.67),'U-cer38-0':(2.6,-14.75),'U-cer38-1':(2.6,-14.75)}
 return {}
def disponer(k,ter,move=None):
 v=calles(k).copy()
 if move is None:move=dest(k)
 assert set(move)==PROP[k]-NIVEL
 v[k]=casa(k,ubicar(k))
 for r in sorted(PROP[k]):
  v[r]=situar_mueble(v[r],ter,move.get(r,(0,0)))
 return v
def diagnostico(k,v,ter):
 for a in sorted(PROP[k]):
  p=v[a];m=p['m']
  if a in NIVEL:continue
  d=sorted((round(q['vis'].distance(p['vis']),2),b)for b,q in v.items()if q['tipo'] not in TIPOS and b!=a and not(a[:-1]==b[:-1]and 'cer'in b))
  g=linea(p['vis'].exterior)
  c=sh.get_coordinates(p['vis'].centroid)[0]
  print(a,'sitio',c.round(2),'dist',d[:2],'caída',round(np.ptp(coords(ter,g)),2),'mar',round(coords(ter,c),2))
def mostrar():
 for k in IDS:
  ter,inf,res=rasar(k,ubicar(k))
  v=disponer(k,ter)
  diagnostico(k,v,ter)
  planta(k,Z/(k+'b.png'),{s:q for s,q in v.items()if q['tipo'] not in TIPOS},ter,tam=39,delta=(0,4)if k!='U01'else (0,0))
if __name__=='__main__':mostrar()
