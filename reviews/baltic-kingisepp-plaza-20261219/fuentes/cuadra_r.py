"""Dos piezas con origen estable, cuatro niveles visibles y superficies de apoyo medibles."""
from ribera_r import *
from aligerar import interiores_ocultos
from piezas_k import formar
from material_k import PREFIJO
import plaza as pk
def pareja_r(k):
 if k=='barrio':return DIR+chr(92)+'barrio_ca.paa',DIR+chr(92)+'camino.rvmat'
 return par(k)
@lru_cache(2)
def pavimentacion(k):
 m=Solar(1,k)
 adoquines(m)
 if k=='K01':
  from borde_calle_k import ala
  for s in (-1,1):ala(m,s)
 t=[]
 for g,k,p in m.road:
  if len(p)==3:t.append(p)
  else:t.extend([p[[0,1,2]],p[[0,2,3]]])
 return np.array(t)
def crear(k,i):
 n=ADIC[k];m=Solar(i,n)
 adoquines(m)
 m.pisos=pavimentacion(n)
 (frente if n=='K01' else patio)(m)
 # Los bancos y demás pies se elevan con el borde de la baldosa nueva.
 ajustes={g:fundir(n,x,y)-z for g,(x,y,z,a)in m.sitios.items()if abs(fundir(n,x,y)-z)>.001}
 for key in ('faces','solids','shadows'):
  vals=[]
  for g,t,p,w in getattr(m,key):
   if g.startswith(('Hierba de lindero','Espigas ','Camino al mercado','Cartel de playa de vías')):continue
   if g in ajustes:p=p+UP*ajustes[g]
   vals.append((g,t,p,w))
  setattr(m,key,vals)
 rodadas_r(m,k)
 if k=='K03':
  preparar_mercado(m);rastros(m)
 else:
  from apartadero_r import cargar
  cargar(m)
 m.antes=m.counts()['tris']
 interiores_ocultos(m)
 for g,t,p,uv in m.faces:
  a=uv[1]-uv[0];b=uv[2]-uv[0]
  assert abs(a[0]*b[1]-b[0]*a[1])>1.e-12,(g,t,p,uv)
  assert len(set(map(tuple,p.round(5))))==len(p),(g,t,p)
  assert np.max(np.abs(uv))<40 and np.isfinite(uv).all()
 return m
PALETA=COLORES+('acera','camino','barrio')
OPCIONES=(crear,PARCHE,PALETA,pareja_r,4)
if __name__=='__main__':
 for k in sys.argv[1:]:
  for i in [1,2,3,4]:
   m=crear(k,i);q=m.counts()
   print(k,i,q['tris'],q['caras'],q['colision'],len(m.road),q['materiales'],flush=True)
   if i==1:
    p=np.concatenate([t for g,c,t,u in m.faces])
    print('límites',p.min(0).round(2),p.max(0).round(2))
