from comun import *
import odol_reader as od
def catalogo():
 items=read(E/'especies.json')
 res={}
 for j,s in items.items():
  p=V/'proyecto04'/s['modelo'];b=p.read_bytes()
  assert s['modelo'].startswith('dz/plants')and code(b)==s['sha']
  a=od.ODOL.from_bytes(b,strict=True);assert not a.lod_errors
  fis=next((k for k in a.lods if abs(k.resolution-1.e13)<1.e7),None)
  vis=[len(k.faces) for k in a.lods if k.resolution<1000]
  assert vis==s['caras']
  ver=len(fis.vertices)if fis else 0
  assert (ver or 1)==s['contacto']
  res[j]=dict(modelo=s['modelo'],sha=code(b),vertices=ver,caras=len(fis.faces)if fis else 0)
 assert len(res)==72
 save(E/'geometria_especies.json',res)
 print('Modelos',len(res),'con geometría física',sum(r['caras']>0 for r in res.values()),'con LOD vacío',sum(r['vertices']==0 for r in res.values()),flush=True)
if __name__=='__main__':catalogo()
