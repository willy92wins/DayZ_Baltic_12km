"""Fuente editable del primer nivel y guías separadas. Un archivo autocontenido por solar."""
from bordes import *
import subprocess as sp
BL=Path('C:/Program Files/Blender Foundation/Blender 5.1/blender.exe')
INS=Path('X:/BALTIC_WORKSPACE/.codex/skills/blender-production/scripts/inspect_asset.py')
def suelo_de_ayuda(k):
 a,x=np.mgrid[-11:12,-11:12];n=len(x)
 i=np.floor(MAT[k][9]/6)+x;j=np.floor(MAT[k][11]/6)+a
 pos=np.stack([6*i,6*j],2).reshape(-1,2)
 loc=dentro(k,pos)
 pts0=np.c_[loc,altura(k,loc)]
 caras=[]
 for r in range(n-1):
  for col in range(n-1):
   q=r*n+col
   caras.extend([(q,q+1,q+n),(q+n,q+1,q+n+1)])
 return pts0.round(6),caras
def trozo(root,sector,mat,pal):
 db=read(mat/'materia.json')
 pub=read(sector/'seleccion.json')
 mod=read(Z/pub['modelos']/'pieza.json')
 assert mod['materia']==sha(mat/'materia.json')
 for n,h in db['src'].items():
  if n.startswith(('baldosa_','oficios_')) and n.endswith(('_nohq.png','_smdi.png')):continue
  p=pal/'texturas'/n
  data=p.read_bytes()
  assert code(data)==h
  grabar(root/'texturas'/n,data)
 with zipfile.ZipFile(IN/OLD['archivo_edicion'])as z:
  ix=json.loads(z.read('sha256.json'))
  for n in ('brotes_ca.png','ornato_co.png','ornato_n.png','ornato_r.png'):
   p='plaza/texturas/'+n;data=z.read(p)
   assert code(data)==ix[p]
   grabar(root/'texturas'/n,data)
 r=read(sector/'registro.json')
 for k in IDS:
  if (root/k/'nivel1.json').exists():continue
  m=hacer(k,1)
  info=geometria(m)
  ue,=[u for u in r if u['ref']==k]
  src=mod['ficheros'][PIEZAS[k]]
  assert src['odol']==ue['sha'] and src['log'][0]['tris']==info['tris']
  caras0=[(g,t,p.round(7),uv.round(8))for g,t,p,uv in m.faces]
  atlas={u:u for _,u,_,_ in caras0}
  cruce={n:linea(g,.215)for n,g in rutas(k).items()}
  if k=='U02':cruce['Giro del camión']=linea(convertir(k,patio()).boundary)
  ref=prototipo(k).read_bytes()
  assert code(ref)==next(u['sha']for u in OLD['registros'] if u['ref']==k)
  hi=native(ref).lods[0]
  q=pts(hi)
  assert len(q)>15000 and np.ptp(q,axis=0).min()>8
  # El modelo claro solo sirve de referencia de volumen. No interviene en la exportación.
  datos=dict(terreno=suelo_de_ayuda(k),caras=caras0,tris=info['tris'],atlas=atlas,
   centro=CENTROS[k],edificio=dict(vert=q.round(6),caras=list(caras(hi)),sha=code(ref)),ubicacion=ue,
   hito=MAT[k],rutas={n:np.c_[xy0,altura(k,xy0)+.105].round(5)for n,xy0 in cruce.items()})
  save(root/k/'nivel1.json',datos)
  print(k,len(caras0),'caras',len(q),'v. apoyo',len(cruce),'guías',flush=True)
def lanzar(root,k,modo,frames):
 stage=root/k
 dest=stage/(k+'_Entorno.blend')
 args=[str(BL),'--background','--factory-startup','--disable-autoexec','--threads','4']
 def ejecutar(q,n):
  log=stage/(n+'.log')
  with log.open('wb')as f:
   proc=sp.Popen(q,cwd=stage,creationflags=sp.CREATE_NO_WINDOW,stdin=sp.DEVNULL,stderr=sp.STDOUT,stdout=f)
   print(k,n,proc.pid,flush=True)
   r=proc.wait()
  if r:print(log.read_text('utf8',errors='replace')[-1160:])
  assert r==0 and dest.is_file()
 if modo=='abrir':args.append(str(dest))
 else:assert not dest.exists()
 ejecutar(args+['--python-exit-code','12','--python',str(F/'escena_entornos.py'),'--',str(stage),k,modo,*frames],modo)
 if modo=='abrir':
  for n in frames:
   h=read(stage/(n+'.json'))
   assert h['artifact_sha256']==sha(dest)and h['sha256']==sha(stage/(n+'.png'))
  if not (stage/'inspeccion.json').is_file():
   ejecutar(args+['--python-exit-code','12','--python',str(INS),'--','--scene','Entorno '+k,'--collection','Obra '+k,'--output',str(stage/'inspeccion.json')],'inspeccion')
  assert read(stage/'inspeccion.json')['saved_file_sha256']==sha(dest)
if __name__=='__main__':
 root=Z/sys.argv[1]
 a=sys.argv[2]
 if a=='datos':trozo(root,*(Z/s for s in sys.argv[3:]))
 else:
  for k in (IDS if sys.argv[3]=='todos'else [sys.argv[3]]):
   if a=='todo':
    if not(root/k/(k+'_Entorno.blend')).exists():lanzar(root,k,'crear',[])
    lanzar(root,k,'abrir',sys.argv[4:])
   else:lanzar(root,k,a,sys.argv[4:])
