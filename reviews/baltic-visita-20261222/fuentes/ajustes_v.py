from base_v import *
import importlib
MOD=dict(zip(KS,'dispensario salvamento invernadero mina cafe liceo horno lecheria banos pesaje colmenar'.split()))
def módulo(k):return importlib.import_module(MOD[k]+'_v')
def intervenir(k,d,recortar,cambiar):
 if hasattr(módulo(k),'editar'):módulo(k).editar(d,recortar,cambiar)
def seleccion(k,m):
 mod=módulo(k)
 if hasattr(mod,'filtrar'):
  def aplica(p):
   n,v=(p['n'],p['v'])if isinstance(p,dict)else(p[0],p[2])
   return mod.filtrar(n,np.array(v).mean(0))
  if k in ('KR01','VO01','GR01'):
   build=m.build
   def rearmar(*a):
    pcs,road=build(*a)
    return [p for p in pcs if aplica(p)],road
   m.build=rearmar
  else:m.parts[:]=[p for p in m.parts if aplica(p)]
 if hasattr(mod,'ajustar'):mod.ajustar(m)
def detalle(k,t):módulo(k).detalle(t)
