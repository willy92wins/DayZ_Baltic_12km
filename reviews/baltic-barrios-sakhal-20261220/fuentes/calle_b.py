"""Comparar la calle real con el relieve y aislar muros o tableros elevados en la llegada."""
from solar_b import *
def esvia(n):return '/pavement/'in n or '/via/'in n
def levantar(k):
 s=Solar(k);d={}
 for j in s.fijos:
  x=s.row(j);n=N[x['model']]
  if not esvia(n):continue
  try:f=forma(n)
  except AssertionError:
   z=crudo(n);assert not any(l.faces for l in z.lods),n
   continue
  if 'W'not in f.v:continue
  w=f.mundo(x['matrix'],'W');tri=w[f.f['W']]
  pts=np.concatenate([tri,tri.mean(1)[:,None],(tri+np.roll(tri,1,1))*.5],axis=1)
  delta=pts[:,:,1]-cot(pts[:,:,::2],H)
  # No usar el tablero como puerta de una casa cuando tiene un salto respecto al terreno.
  excluir=poligonos(w,f.f['W'][delta.max(axis=1)>.186])
  d[str(j)]=dict(id=int(x['ids']),modelo=n,sha=f.sha,escalon=float(delta.max()),minimo=float(delta.min()),bloqueo=sh.to_wkb(excluir,hex=True),superficie=tri)
 if d:save(T/'pisos'/f'{nombre(k)}.json',dict(origen=WP,calle=d))
 print(k,len(d),sum(v['escalon']>.186 for v in d.values()),flush=True)
def leer(s):
 p=T/'pisos'/f'{nombre(s.k)}.json'
 if p.is_file():
  d=read(p);assert d['origen']==WP
  return {int(i):a for i,a in d['calle'].items()}
 return {}
if __name__=='__main__':
 for k in (sys.argv[1:]or POB.keys()):levantar(k)
