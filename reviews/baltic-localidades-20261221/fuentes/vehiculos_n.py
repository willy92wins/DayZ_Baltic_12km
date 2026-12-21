"""Comprobar el contacto visible de los vehículos abandonados colocados en los núcleos.
La prueba estudia el LOD de detalle. La huella envolvente es un indicador visual,
no una simulación de suspensión o masas. Excluye las caras sin superficie.
"""
from area_n import *

def apoyos(plan,zona):
 pp=read(T/plan/'obra.json')
 utilizar(zona_alturas(pp))
 wr=read(T/zona/'wrp.json')
 assert wr['alturas']==code(relieve().tobytes())==ALTURA_SV
 ns=read(T/zona/'registro.json')
 d={j['id']:j for j in ns}
 zz=[]
 for o in pp['nuevos']:
  if 'wreck_'not in o['path'].lower():continue
  me=d[o['id']]
  assert me['matrix']==o['matrix']and me['path']==o['path']
  f=forma(o['path']);assert f.sha==o['sha']
  tri=f.f["V"]
  a,b,c=f.v["V"][tri].transpose(1,0,2)
  keep=np.linalg.norm(np.cross(a-b,a-c),axis=1)>1.e-7
  ix=np.unique(tri[keep].ravel())
  q=f.v["V"][ix];v=f.mundo(o['matrix'],'V')[ix]
  diff=v[:,1]-elev(v[:,::2])
  lo=q.min(0);hi=q.max(0);mitad=.5*(lo+hi);sem=.5*(hi-lo)
  x,y,z=((q-mitad)/sem).T
  contacto=[]
  for iz,de in [(-1,-1),(1,-1),(-1,1),(1,1)]:
   r=(iz*x>.27)&(de*z>.25)
   j=np.where(r)[0][np.argmin(diff[r])]
   contacto.append([round(float(diff[j]),4),*[float(t)for t in np.round(q[j],3)]])
  suelo=q[diff<0][:,::2]
  pol=sh.convex_hull(sh.multipoints(suelo))
  zz.append(dict(id=o['id'],ref=o['ref'],uso=o['uso'],minimo=round(float(diff.min()),4),huella=round(float(pol.area),3),centro=bool(pol.covers(sh.Point(mitad[::2]))),cuartos=contacto))
 assert len(zz)==36 and len({u['id']for u in zz})==len(zz)
 for u in zz:
  assert u['centro'] and u['huella']>0 and sum(p[0]<0 for p in u['cuartos'])>=3,u['ref']
 return dict(mundo=wr['wrp'],alturas=wr['alturas'],registros=sha(T/zona/'registro.json'),
             medida='Distancia vertical en metros al suelo, seguida por las tres coordenadas locales. Los signos de X y Z se ordenan --, +-, -+, ++. El signo negativo de la distancia indica contacto bajo la superficie.',
             huella='Área en m² de la envolvente convexa en planta de los vértices en contacto. El parámetro centro indica si incluye la proyección del centro de la caja visual.',
             vehiculos=zz)

if __name__=='__main__':
 res=apoyos(*sys.argv[1:])
 print(len(res['vehiculos']),res['mundo'])
 save(E/'apoyos-vehiculos.json',res)
