from ajardinar import *
import subprocess as sp
BL=Path('C:/Program Files/Blender Foundation/Blender 5.1/blender.exe')
INS=Path('X:/BALTIC_WORKSPACE/.codex/skills/blender-production/scripts/inspect_asset.py')
def superficie():
 # Sólo de estudio. Misma diagonal que territorio.coords en la cuadrícula del WRP.
 a,x=np.mgrid[-16:17,-16:17];n=len(x)
 i=np.floor(X0/6)+x;j=np.floor(Y0/6)+a
 pos=np.stack([6*i,6*j],2).reshape(-1,2)
 loc=xy(pos)
 pts=np.c_[loc,rasante(loc)]
 caras=[]
 for r in range(n-1):
  for col in range(n-1):
   q=r*n+col
   caras.extend([(q,q+1,q+n),(q+n,q+1,q+n+1)])
 return pts,caras
def preparar(root,mat):
 assert root.is_relative_to(Z)
 ref=[(str(IN/'Moskovski.blend'),'Estación M01','1fae2435f36dd80129b28e8e98a3e1c05c8069a986ccc8d3033a3352294c9728'),
      (str(IN/'Anden.blend'),'Cabecera · M01','2bb95186aee2c4c6342b035db7361745989218539654733cc9f15bce18a82aea')]
 save(root/'patio.json',dict(referencias=ref))
 # El estudio puede comenzar con los originales mientras se comprimen los mapas.
 # En el cierre se contrasta el mismo conjunto con los PAA ya convertidos.
 if mat.name.startswith('text'):
  fuentes={p.name:sha(p) for p in (mat/'texturas').glob('*.png')}
  assert len(fuentes)==11
 else:fuentes=read(mat/'materia.json')['src']
 dest=root/'texturas';dest.mkdir(parents=True,exist_ok=True)
 for fn,h in fuentes.items():
  p=dest/fn
  put(p,(mat/'texturas'/fn).read_bytes())
  assert sha(p)==h
 todo=[];n=0
 for parte in PARTES:
  m=hacer(parte,1)
  n+=m.counts()['tris']
  todo.extend(m.bundle()['caras'])
 atlas={k:k for g,k,p,u in todo}
 save(root/'nivel1.json',dict(terreno=superficie(),caras=todo,tris=n,atlas=atlas,estacion='Moskovski'))
 print('Obra',n,len(todo),len(atlas),flush=True)
def lanzar(root,modo,vistas):
 assert BL.is_file()
 blend=root/'Plaza.blend'
 if modo!='crear':assert blend.exists()
 else:assert not blend.exists()
 args=[str(BL),'--background','--factory-startup','--disable-autoexec','--threads','5']
 if modo!='crear':args+=[str(blend)]
 args+=['--python-exit-code','12','--python',str(R/'fuentes/reabrir.py'),'--',str(root),'1',modo,*vistas]
 log=root/('estudio-'+modo+('-'+vistas[2]if len(vistas)>2 else '')+'.log')
 with log.open('wb')as f:
  inicio=time.monotonic()
  p=sp.Popen(args,cwd=root,creationflags=sp.CREATE_NO_WINDOW,stdin=sp.DEVNULL,stderr=sp.STDOUT,stdout=f)
  print('Blender',modo,p.pid,flush=True)
  res=p.wait()
 print(res,round(time.monotonic()-inicio,1),log.stat().st_size,flush=True)
 if res!=0:print(log.read_text('utf8',errors='replace')[-1173:])
 assert res==0 and blend.is_file()
 for n in vistas[2:]:
  d=read(root/(n+'.json'));assert sha(root/(n+'.png'))==d['sha256']
  print(d['id'],d['seconds'],flush=True)
if __name__=='__main__':
 root=Z/sys.argv[1]
 if sys.argv[2]=='nuevo':
  preparar(root,Z/sys.argv[3])
  lanzar(root,'crear',[])
  if len(sys.argv)>4:lanzar(root,'abrir',sys.argv[4:])
 else:lanzar(root,sys.argv[2],sys.argv[3:])
