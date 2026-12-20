"""Vistas peatonales y editables. Conserva el edificio publicado y sustituye los accesos."""
import plaza as pk
from estudio_k import *
from cuadra_r import crear,anden
import os,hashlib
os.environ['TEMP']=os.environ['TMP']=str(pk.T)
def datos_modelo(root,k):
 d=read(pk.Z/'autoria5'/k/'nivel1.json')
 assert d['tris']=={'K01':38480,'K02':31111}[k] and d['centro']==list(CEN[k])
 ruta=root/k/'texturas';ruta.mkdir(exist_ok=True,parents=True)
 for a in list(Path(d['texturas']).glob('*.png'))+[pk.T/'barniz1/texturas/barrio_ca.png']:
  if not (ruta/a.name).exists():(ruta/a.name).hardlink_to(a)
  assert (ruta/a.name).samefile(a)
 f=pk.BD/pk.PBO
 with f.open('rb') as src:b=get(src,pk.table(f)[1]['moskovski/brotes_ca.paa'])
 a,_,_=mip(b)
 if not (ruta/'brotes_ca.png').exists():png(a,ruta,'brotes_ca')
 kk='K03'if k=='K01' else'K04'
 v=crear(kk,1)
 if k=='K02':
  pl=anden().copy()
  for i,t in enumerate(pl):
   if np.cross(t[1]-t[0],t[2]-t[0])[2]<0:pl[i]=t[::-1]
  pos,ix=np.unique(pl.reshape(-1,3),axis=0,return_inverse=True)
  caras=ix.reshape(-1,3).tolist()
  bordes=pk.collections.Counter(tuple(sorted((r[i-1],r[i])))for r in caras for i in range(3))
  n=len(pos)
  caras+= [[a,b,b+n,a+n]for (a,b),c in bordes.items()if c==1]
  d['ayudas'][-1]=('Guía del andén con su curva',(np.r_[pos,pos-[0,0,1.655]],caras),(.166,.15,.133,1))
 capas={n:base_de(n)for n in sorted(set(i[1] for i in d['caras'])|set(v.counts()['materiales']))}
 enlace={k:[(p,firma(archivo(p)))for p in pbr(k)]for k in capas if k in LIGA}
 d.update(atlas=capas,juego=enlace,interprete=sys.executable,texturas=str(ruta),alrededores=v.visual(),centro_aux=PARCHE[kk],tris_aux=v.counts()['tris'])
 print(k,kk,d['tris'],d['tris_aux'],flush=True)
 save(root/k/'nivel1.json',d)
def lanzar(root,k,modo,frames):
 stage=root/k
 dest=stage/(k+'_Kingisepp.blend')
 args=[str(BL),'--background','--factory-startup','--disable-autoexec','--threads','5']
 def ejecutar(q,n):
  log=stage/(n+('-'+frames[0] if n=='abrir'and frames else '')+'.log')
  with log.open('wb')as f:
   proc=sp.Popen(q,cwd=stage,creationflags=sp.CREATE_NO_WINDOW,stdin=sp.DEVNULL,stderr=sp.STDOUT,stdout=f)
   print(k,n,proc.pid,flush=True)
   r=proc.wait()
  if r:print(log.read_text('utf8',errors='replace')[-1160:])
  assert r==0 and (modo=='previa'or dest.is_file())
 if modo=='abrir':args.append(str(dest))
 else:assert not dest.exists()
 ejecutar(args+['--python-exit-code','12','--python',str(pk.F0/'escena_r.py'),'--',str(stage),k,modo,*frames],modo)
 if modo=='abrir':
  for n in frames:
   h=read(stage/(n+'.json'))
   assert h['artifact_sha256']==sha(dest)and h['sha256']==sha(stage/(n+'.png'))
  if not (stage/'inspeccion.json').is_file():
   ejecutar(args+['--python-exit-code','12','--python',str(INS),'--','--scene','Kingisepp '+k,'--collection','Obra '+k,'--output',str(stage/'inspeccion.json')],'inspeccion')
  assert read(stage/'inspeccion.json')['saved_file_sha256']==sha(dest)
if __name__=='__main__':
 root=pk.T/sys.argv[1]
 a=sys.argv[2];k=sys.argv[3]
 if a in ('crear','previa'):datos_modelo(root,k)
 lanzar(root,k,a,sys.argv[4:])
