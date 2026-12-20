from tierra import *
import gc
def uvprueba(i):
 p=pose(i)
 l=odol(i).lods[0]
 if len(l.uv_sets)<2:return []
 u=np.array(l.uv_sets[1].uv_data).reshape(-1,2)
 loc=np.array([xyz(q)for q in l.vertices])@p[:3]+p[3]
 out=[]
 for s in l.sections:
  if s.material_index<0:continue
  mat0=l.materials[s.material_index].material_name.lower().replace('\\','/')
  if 'riberas51'not in mat0:continue
  ii=np.unique([idx for f in sel(l,s)for idx in f.vertex_indices])
  tex=u[ii]*4096.;V=loc[ii,::2]
  tr=[]
  for j,h in reg.items():
   if i not in h['id']:continue
   goal=(V-h['centro'])/[h['paso'],-h['paso']]+336.+h['esquina']
   tr.append([float(np.max(abs(goal-tex))),j])
  e,k=min(tr)
  assert e<.68,(i,tr)
  out.append([i,Path(mat0).stem,k,len(ii),round(e,4)])
 return out
def uvtest():
 # Atribuir cada parte por el UV que lee el P3D. Una pieza puede compartir más de un material.
 ids0=set()
 for k in ('ZS','ZT','ZP','SA','SB','KR','KO','TI','TF'):
  x,z,a,b=centros[k]
  d=mesa(x,z,2*max(a,b)+2.5,271)
  show=(d['g']>d['terra']-.05)&np.isin(d['tipo'],[2,3,4])&(mascara(k,d['X'],d['Z'])>.02)
  ids0.update(np.unique(d['m'][show]).tolist())
 rows=[]
 for i in sorted(ids0):
  a=uvprueba(i);print(i,[(k,n.split('_')[-1],cnt,err)for _,n,k,cnt,err in a],flush=True);rows.extend(a);gc.collect()
 save(work/'mapa_uv.json',rows)
if __name__=='__main__':uvtest()
