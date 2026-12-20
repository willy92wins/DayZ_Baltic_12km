"""M01. Compilación y relectura de todos los mapas, con rutas virtuales del propio PBO."""
from lectura_paa import *
from fabrica import SUPERFICIES as MAPAS
import subprocess as sp
KIT=Path('C:/Program Files (x86)/Steam/steamapps/common/DayZ Tools/Bin')
CONV=KIT/'CfgConvert/CfgConvert.exe'
IMG=KIT/'ImageToPAA/ImageToPAA.exe'
DIR=DIRECT.replace('/','\\')
def aplicar(args,cwd=None):
 res=sp.run(args,creationflags=sp.CREATE_NO_WINDOW,capture_output=True,stdin=sp.DEVNULL,cwd=cwd)
 assert res.returncode==0,(args,res.returncode,res.stdout[-600:],res.stderr[-600:])
 return (res.stdout+res.stderr).decode('utf8',errors='replace')
def convertir(p,q,operacion='-bin'):
 assert not q.exists()
 r=aplicar([CONV,operacion,'-dst',q,p])
 assert q.is_file()and q.stat().st_size>30,(p,q,r)
 return r
def pareja(k):
 return (DIR+'\\'+k+('_ca' if k in ('vidrio','calado')else '_co')+'.paa',DIR+'\\'+k+'.rvmat')
def texto(k):
 glass=k=='vidrio'
 sp=800 if glass else 80
 ref=DIR+'\\'+k
 etapas=[ref+'_nohq.paa'if k not in ('vidrio','calado') else '#(argb,8,8,3)color(0.5,0.5,1,1,NOHQ)',
         '#(argb,8,8,3)color(0.5,0.5,0.5,1,DT)',
         '#(argb,8,8,3)color(0,0,0,0,MC)',
         '#(argb,8,8,3)color(1,1,1,1,AS)',
         ref+'_smdi.paa' if k not in ('vidrio','calado')else ('#(argb,8,8,3)color(0,1,1,1,SMDI)'if glass else '#(argb,8,8,3)color(1,0.07,0.8,1,SMDI)'),
         '#(ai,32,128,1)fresnel(1.65,1.61)'if not glass else '#(ai,64,64,1)fresnelGlass(1.49)',
         r'dz\data\data\env_land_co.paa'if glass else '#(argb,8,8,3)color(0,0,0,1,CO)']
 lines=['ambient[]={1,1,1,1};','diffuse[]={1,1,1,1};','forcedDiffuse[]={0,0,0,0};',
        'emmisive[]={0,0,0,1};',('specular[]={0.47,0.50,0.52,1};' if glass else 'specular[]={1,1,1,1};'),f'specularPower={sp};',
        'PixelShaderID="Super";','VertexShaderID="Super";']
 for i,a in enumerate(etapas,1):
  lines.extend([f'class Stage{i}','{',f'  texture="{a}";','  uvSource="tex";','  class uvTransform','  {',
   '    aside[]={1,0,0};','    up[]={0,1,0};','    dir[]={0,0,1};','    pos[]={0,0,0};','  };','};'])
 return ('\r\n'.join(lines)+'\r\n').encode('ascii')
def convertir_mapa(p,dest):
 q=dest/(p.stem+'.paa')
 if not q.exists():
  report=aplicar([IMG,p,q])
  assert q.exists(),report
 kind=p.stem.split('_')[-1]
 reja=p.stem=='calado_ca'
 b=q.read_bytes()
 x,z,sizes=mip(b)
 y=np.array(Image.open(p))
 esperado={'revoco':[4096,4096],'alero':[4096,2048],'muelle':[4096,4096],'viajero':[4096,2048],'vestibulo':[4096,4096],'dameros':[4096,2048],'calado':[1024,1024],'vidrio':[512,512]}.get(p.stem.split('_')[0],[2048,2048])
 assert sizes[0]==esperado and sizes[-1]==([8,4] if esperado==[4096,2048] else [4,4]),(p,sizes)
 if not reja:assert z==('0xff05'if kind in ('nohq','ca')else '0xff01')
 # SWIZ de esta versión del conversor: X recuperado desde el complemento de A.
 if kind=='nohq':
  assert b'GGATZIWS\x04\x00\x00\x00\x05\x04\x02\x03'in b and not np.any(x[:,:,0])
  x[:,:,0]=255-x[:,:,3]
 t=y.shape[2]
 a=x[::3,::3,:t].astype('int16');r=y[::3,::3,:t].astype('int16')
 err=np.abs(a-r).mean((0,1))if not reja else np.abs(a-r)[r[:,:,3]==255].mean(0)
 if reja:assert (a[:,:,3]!=r[:,:,3]).mean()<.001
 assert max(err)<9,(p,err)
 if kind=='nohq':
  assert np.corrcoef(a[:,:,0].ravel(),r[:,:,0].ravel())[0,1]>.95
  assert np.corrcoef(a[:,:,1].ravel(),r[:,:,1].ravel())[0,1]>.87
 if kind=='ca'and not reja:assert 27<a[:,:,3].mean()<75
 print(p.name,z,len(b),err.round(2),flush=True)
 return dict(origen=sha(p),paa=code(b),bytes=len(b),mip=sizes,formato=z,error_absoluto_medio=err.round(4),media=a.mean((0,1)).round(2))
def preparar(t,root,reusar=None):
 d=root/'materiales';cfg=root/'texto'
 d.mkdir(exist_ok=True,parents=True);cfg.mkdir(exist_ok=True)
 mat={};paa={}
 ref=read(reusar/'materia.json') if reusar else dict(mat={},paa={})
 for k in (*MAPAS,'vidrio','calado'):
  for ext in (['ca'] if k in ('vidrio','calado') else ['co','nohq','smdi']):
   p=t/'texturas'/(k+'_'+ext+'.png')
   if p.stem in ref['paa'] and sha(p)==ref['paa'][p.stem]['origen']:
    q=reusar/'materiales'/(p.stem+'.paa')
    assert sha(q)==ref['paa'][p.stem]['paa'] and ref['ImageToPAA']==sha(IMG)
    copia=d/q.name
    if not copia.exists():copia.hardlink_to(q)
    assert sha(copia)==ref['paa'][p.stem]['paa']
    paa[p.stem]=ref['paa'][p.stem]
   else:paa[p.stem]=convertir_mapa(p,d)
  x=cfg/(k+'.rvmat');y=d/x.name
  put(x,texto(k))
  if not y.is_file():convertir(x,y)
  assert y.read_bytes().startswith(b'\0raP')
  mat[k]=dict(cpp=sha(x),bin=sha(y))
 assert len(paa)==3*len(MAPAS)+2 and len(mat)==len(MAPAS)+2
 save(root/'materia.json',dict(paa=paa,mat=mat,ImageToPAA=sha(IMG),CfgConvert=sha(CONV)))
if __name__=='__main__':preparar(T/sys.argv[1],T/sys.argv[2],T/sys.argv[3]if len(sys.argv)>3 else None)
