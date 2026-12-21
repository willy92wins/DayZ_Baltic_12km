from materials import *
from architecture import parts
from palette import acabado,uv,GLASS
from pathlib import Path
import numpy as np
import sys,shutil,re,io,struct
sys.path.insert(0,'X:/BALTIC_WORKSPACE/DayZ-Modding-Knowledge-Pack/tools/py3d')
import py3d
data=SRC/'data'
paths['glass']=GLASS+'_ca.paa'
def material(n):return GLASS+'.rvmat' if n=='glass' else rv(n)
def bs(p):return str(p).replace('/',chr(92))
ROAD='dz/surfaces/data/roadway/concrete_int.paa'
def export():
    refs=set();model=py3d.P3D()
    for res in (1.,2.,3.,10000.,1.e13,3.e15,6.e15,7.e15):
        l=py3d.LOD();l.resolution=res;model.lods.append(l);normal_ids={}
        if res==1.e13:l.properties.update({'class':'house','map':'house','autocenter':'0','damage':'no'})
        solids=[]
        for p in parts:
            if p['n']=='Umbral' and res in (1e13,6e15,7e15):
                for a,b,c in [(0,1,2),(0,2,3)]:
                    solids.append(p|dict(v=[p['v'][j] for j in (a,b,c,a+4,b+4,c+4)],f=[(0,2,1),(3,4,5),(0,1,4,3),(1,2,5,4),(2,0,3,5)]))
            elif res>=10000 and 'fisico' in p:
                vv,ff=p['fisico']
                solids.append(p|dict(v=vv,f=ff))
            else:solids.append(p)
        for p in sorted(solids,key=lambda p:p['m']):
            if res<4 and p['l']<res:continue
            if res>=10000 and not (p['r'] if res==3.e15 else p['c']):continue
            if res==10000 and p['n']=='Umbral':continue
            pts=np.array(p['v']);raw=p['f'] if res!=3.e15 else [p['f'][1]]
            used=sorted(set(j for f in raw for j in f))
            off=len(l.points);fo=len(l.faces)
            ids={}
            for i in used:
                ids[i]=len(l.points);v=py3d.Point();v.coords=tuple(pts[i]);l.points.append(v)
            for original in raw:
                for s in range(1,len(original)-1):
                    face=[original[j] for j in (0,s,s+1)]
                    v=pts[face]
                    n=np.cross(v[1]-v[0],v[2]-v[0]);n/=np.linalg.norm(n)
                    key=tuple(n.round(6))
                    if key not in normal_ids:normal_ids[key]=len(l.facenormals);l.facenormals.append(tuple(n))
                    f=py3d.Face(l.points,l.facenormals)
                    finish=acabado(p,n) if res<4 else p['m']
                    if res<4:f.texture=bs(paths[finish]);f.material=bs(material(finish))
                    if res==3.e15:f.texture=bs(ROAD);assert n[2]>.85
                    refs.update(x for x in (f.texture,f.material) if x)
                    proj=uv(finish,[pts[i] for i in original],n)
                    for i,j in zip(face,(0,s,s+1)):
                        a=py3d.Vertex(l.points,l.facenormals);a.point_index=ids[i];a.normal_index=normal_ids[key];x,y=proj[j];a.uv=(x,1-y);f.vertices.append(a)
                    l.faces.append(f)
            if res in (1e13,6e15,7e15):
                l.set_selection('Component%03d'%(len(l.selections)+1),point_idx=range(off,len(l.points)),face_idx=range(fo,len(l.faces)))
        if res==1.e13:l.set_total_mass(128*len(l.points))
        print(res,len(l.points),len(l.faces),flush=True)
    py3d.blender_to_dayz(model)
    model.save(SRC/(NAME+'.p3d'),verify=True)
    (SRC/'$PBOPREFIX$').write_text(NAME)
    (SRC/'config.cpp').write_text('class CfgPatches { class blt_once_to01 { units[]={"Land_BLT_Once_TO01"}; weapons[]={}; requiredVersion=0.1; requiredAddons[]={"DZ_Data","DZ_Structures","DZ_Structures_Furniture","DZ_Surfaces"}; }; }; class CfgVehicles { class HouseNoDestruct; class Land_BLT_Once_TO01: HouseNoDestruct { scope=2; displayName="Tosno - dispensario ferroviario"; model="\\\\blt_once_to01\\\\blt_once_to01.p3d"; }; };'.replace('\\\\','\\'))
    (SRC/'model.cfg').write_text('class CfgModels { class Default { sectionsInherit=""; sections[]={}; skeletonName=""; }; class blt_once_to01: Default {}; };')
    for rel in sorted(refs):
        if not rel.endswith('rvmat'):continue
        path=(DZ if rel.lower().startswith('dz') else SRC.parent)/rel
        txt=path.read_text(encoding='latin1')
        refs.update(x for x in re.findall(r'(?:texture|surfaceInfo)\s*=\s*"([^"]+)"',txt,re.I) if not x.startswith('#'))
    for rel in sorted(refs):
        if not rel.lower().startswith('dz'):continue
        src=DZ/rel
        assert src.exists(),src
        dest=SRC.parent/rel
        dest.parent.mkdir(parents=True,exist_ok=True)
        if not dest.exists():shutil.copyfile(src,dest)
def pack():
    native=R/'Cache/native';out=native/'bin';stage=native/'stage'/NAME;dest=R/('@'+NAME)/'Addons';res=native/'resources'
    for d in (out,stage,dest,res):d.mkdir(parents=True,exist_ok=True)
    B=BIN/'Binarize/binarize.exe'
    args=f'"{B}" -targetBonesInterval=56 -maxProcesses=1 -always -silent -addon="{SRC.parent}" -textures="{res}" -binpath="{B.parent}" "{SRC}" "{out}" "{NAME}.p3d"'
    with (R/'qa/native.log').open('wb') as log:
        q=subprocess.run(args,cwd=SRC.parent,stdout=log,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW);q.check_returncode()
    p=next(out.rglob(NAME+'.p3d'));assert p.read_bytes()[:8]==b'ODOL'+struct.pack('<I',56)
    shutil.copyfile(p,stage/p.name);shutil.copytree(data,stage/'data',dirs_exist_ok=True)
    run([BIN/'CfgConvert/CfgConvert.exe','-bin','-dst',stage/'config.bin',SRC/'config.cpp'],SRC.parent)
    run([BIN/'PboUtils/FileBank.exe','-property','product=dayz ugc','-property','prefix='+NAME,'-dst',dest,stage],native)
    print('Packed',dest,flush=True)
if __name__=='__main__':export();pack()



