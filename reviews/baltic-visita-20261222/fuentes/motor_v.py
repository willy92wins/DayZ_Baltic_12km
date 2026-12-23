"""Compila una revisión en una caja nueva. El directorio dz se usa solo para lectura."""
from base_v import *
import autor_v,odol_reader as od
from taller_v import Taller,kind,vec,rot,GEOM,MEM,VIEW,FIRE,ROAD
from puertas_v import cfg
def compile_one(k,n):
 import _winapi
 root,src=autor_v.fuente(k,n)
 import ajustes_v
 taller=Taller(k,src)
 ajustes_v.detalle(k,taller)
 cfg(taller);taller.guardar()
 print(k,'piezas',len(taller.proxies),'hojas',len(taller.doors),flush=True)
 box=root/'nativo';out=box/'compiled';textures=box/'resources';stage=box/'stage'/pref(k);dest=box/'Addons'
 for path in [out,textures,stage,dest]:path.mkdir(parents=True,exist_ok=True)
 project=box/'project';d=project/pref(k);project.mkdir(exist_ok=True)
 assert not d.exists()
 shutil.copytree(src,d)
 dz=project/'dz';assert not dz.exists()
 _winapi.CreateJunction(str((DZ/'dz').resolve()),str(dz))
 assert dz.is_junction() and dz.samefile(DZ/'dz')
 try:
  exe=BIN/'Binarize/binarize.exe'
  cmd=f'"{exe}" -targetBonesInterval=56 -maxProcesses=1 -always -silent -addon="{project}" -textures="{textures}" -binpath="{exe.parent}" "{d}" "{out}" "{pref(k)}.p3d"'
  logrun(cmd,project,box/'motor.log')
 finally:
  if dz.is_junction()and dz.parent.resolve()==project and dz.samefile(DZ/'dz'):os.rmdir(dz)
 compiled=next(out.rglob(pref(k)+'.p3d'))
 assert compiled.read_bytes()[:8]==b'ODOL'+struct.pack('<I',56)
 shutil.copyfile(compiled,stage/compiled.name)
 for p in src.rglob('*'):
  if p.is_file()and p.suffix.lower() in ('.rvmat','.paa','.bisurf','.emat'):
   target=stage/p.relative_to(src);target.parent.mkdir(exist_ok=True,parents=True);shutil.copyfile(p,target)
 logrun([BIN/'CfgConvert/CfgConvert.exe','-bin','-dst',stage/'config.bin',src/'config.cpp'],src.parent,box/'cfg.log')
 logrun([BIN/'PboUtils/FileBank.exe','-property','product=dayz ugc','-property','prefix='+pref(k),'-dst',dest,stage],box,box/'pbo.log')
 pkg=dest/(pref(k)+'.pbo')
 assert pkg.stat().st_size>10000
 return root
def revisar(k,n):
 root=T/'piezas'/k/n;box=root/'nativo';pre=pref(k);stage=box/'stage'/pre;p=stage/(pre+'.p3d')
 a=read(root/'edicion.json');assert a['k']==k
 mo=od.ODOL.from_bytes(p.read_bytes(),strict=True)
 levels={kind(l):l for l in mo.lods}
 c=vec(mo.model_info.bounding_center)
 assert np.abs(c).max()<.0001,c
 assert all(j in levels for j in (1,GEOM,VIEW,FIRE))
 print(k,'niveles',[(r,len(l.vertices),len(l.faces),len(l.proxies))for r,l in levels.items()],flush=True)
 if a['puertas']:
  anim={m.anim_name.lower():m for m in mo.animations.classes}
  assert set(anim)=={v['bone']for v in a['puertas']},list(anim)
  for v in a['puertas']:
   name=v['bone'];an=anim[name];src=v['fuente']
   assert an.anim_source.lower()==src
   if src!=name:
    par=[q['bone']for q in a['puertas']if q['fuente']==src]
    assert len(par)==2
    for r in (GEOM,VIEW,FIRE,MEM):
     selec={s.name.lower():s for s in levels[r].named_selections}
     for campo in ('selected_vertices','selected_faces'):
      ids=[set(getattr(selec[n],campo))for n in par]
      assert not ids[0]&ids[1] and set(getattr(selec[src],campo))==ids[0]|ids[1]
   if 'desliza'in v:
    assert an.anim_type==4 and an.offset1==1 and an.offset0==0
    j=mo.animations.classes.index(an)
    assert np.linalg.norm(vec(mo.animations.axis_data[0][j][1])-[v['desliza'],0,0])<.001
   else:assert abs(an.angle1-v['angulo'])<1e-5 and an.anim_type==0
   for r,l in levels.items():
    if r in (GEOM,VIEW,FIRE) or r<9:
     s=next((x for x in l.named_selections if x.name.lower()==name),None)
     assert s and (len(s.selected_faces)or len(s.selected_vertices)or len(s.sections)),(r,name)
   l=levels[MEM];ns={s.name.lower():s for s in l.named_selections}
   for sel,amt in [(name,1),(name+'_axis',2),(src+'_action',1)]:assert len(ns[sel].selected_vertices)==amt,(name,sel)
   pts=[vec(l.vertices[ii])for ii in ns[name+'_axis'].selected_vertices]
   assert np.linalg.norm(pts[0]-np.asarray(v['eje'])[[0,2,1]])<.001
   if 'desliza'in v:assert abs(pts[1][0]-pts[0][0]-v['desliza'])<.001
   else:assert pts[1][1]>pts[0][1]+1.8
 def norm(p):return p.replace('\\','/').lower().strip('/').removesuffix('.p3d')
 for r,l in levels.items():
  expected=[x for x in a['proxies'] if r in x['niveles']]
  if not expected and not l.proxies:continue
  assert len(expected)==len(l.proxies),(r,len(expected),len(l.proxies))
  for pr in l.proxies:
   tr=pr.transformation;pos=vec(tr.position)+c
   near=[q for q in expected if norm(pr.model)==norm(q['path']) and np.linalg.norm(q['pos']-pos)<.002]
   assert len(near)==1,(r,pr.model,pos)
   R=np.array([vec(c) for c in tr.orientation.columns])
   ref=near[0].get('R',rot(near[0]['yaw']))
   assert np.max(abs(R-ref))<.003,(pr,R,ref)
   expected.remove(near[0])
  assert not expected
 audit=dict(k=k,caja=n,sha=sha(p),pbo=sha(box/'Addons'/(pre+'.pbo')),cfg=sha(stage/'config.bin'),modelo=sha(root/'edicion.json'),puertas=len(a['puertas']),vanilla=len(a['proxies']),lods=[dict(res=float(r),puntos=len(l.vertices),caras=len(l.faces),proxies=len(l.proxies),secciones=len(l.sections)) for r,l in levels.items()])
 save(root/'nativo.json',audit)
 print('ODOL y referencias',k,audit['pbo'][:12],flush=True)
if __name__=='__main__':
 k,n=sys.argv[1:3]
 if 'sololectura'not in sys.argv:compile_one(k,n)
 revisar(k,n)
