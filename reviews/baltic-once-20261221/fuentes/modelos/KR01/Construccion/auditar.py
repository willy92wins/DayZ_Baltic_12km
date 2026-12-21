from juego import *
from collections import Counter
import re
def run():
 p=OUT/'Verificacion.json';q=json.loads(p.read_text());path=SRC/(PRE+'.p3d')
 with path.open('rb') as f:model=py.P3D(f)
 shadow=next(l for l in model.lods if l.resolution==10000)
 edges=Counter()
 for f in shadow.faces:
  z=[v.point_index for v in f.vertices];assert len(z)==3
  edges.update(zip(z,z[1:]+z[:1]))
 assert all(n==1 and edges[(j,i)]==1 for (i,j),n in edges.items())
 uvbad=0;worst=0;amin=1e6
 for l in model.lods[:4]:
  for f in l.faces:
   uv=np.array([v.uv for v in f.vertices]);worst=max(worst,float(abs(uv).max()))
   a,b=uv[1]-uv[0],uv[2]-uv[0];det=abs(a[0]*b[1]-a[1]*b[0]);amin=min(amin,det)
   uvbad+=int(det<1e-11)
 assert uvbad==0,uvbad
 stage=BOX/'native/stage'/PRE
 comp=BOX/'native/compiled'/(PRE+'.p3d')
 data=q['sha256']
 assert (stage/(PRE+'.p3d')).read_bytes()==comp.read_bytes()
 assert q['levels'][0]['vertices']<32768
 cpp=BOX/'native/releido.cpp';native([TOOLS/'CfgConvert/CfgConvert.exe','-txt','-dst',cpp,stage/'config.bin'])
 txt=cpp.read_text(encoding='utf-8-sig')
 assert re.search(r'class\s+Land_BLT_Once_KR01\s*:\s*HouseNoDestruct',txt) and PRE+'.p3d' in txt
 o=ODOL.from_bytes(comp.read_bytes(),strict=True);lod=o.lods[0]
 cen=o.model_info.bounding_center;c=np.array([cen.x,cen.y,cen.z]);vv=np.array([[p.x,p.y,p.z]for p in lod.vertices])+c
 lower=np.array([.80,.25,4.22]);upper=np.array([2.4,2.1,4.59]);hit=[]
 for i,f in enumerate(lod.faces):
  pp=vv[f.vertex_indices]
  if (pp.max(0)>lower).all() and (pp.min(0)<upper).all():hit.append(i)
 assert not hit,hit
 q['galeria_auxiliar']={'envolvente_paso':[lower.tolist(),upper.tolist()],'caras_visuales_en_caja':len(hit)}
 q.update(sombra={'triangulos_fuente':len(shadow.faces),'aristas_cerradas':len(edges)//2,'shadowvolume_en_odol':any(l['res']==10000 for l in q['levels']),'sombra_en_juego':'pendiente'},uv=dict(degeneradas=uvbad,max_abs=worst,min_determinante=amin),mlod_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),odol_sha256=hashlib.sha256(comp.read_bytes()).hexdigest(),config_compilada_verificada=True)
 p.write_text(json.dumps(q,indent=2));print(q['sombra'],q['uv'])
if __name__=='__main__':run()


