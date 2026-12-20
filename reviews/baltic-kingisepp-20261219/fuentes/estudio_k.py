"""Escenas de trabajo y editables. Referencias y recorridos se desligan de la pieza."""
from solar_k import *
from despiece_k import ensamblada as construir,CEN
from anexos_k import completar,PARCHE
from materiales_juego import mip
from pasta_k import png
from revestir_k import base_de,LIGA,pbr,archivo
import subprocess as sp
BL=Path('C:/Program Files/Blender Foundation/Blender 5.1/blender.exe')
INS=Path('X:/BALTIC_WORKSPACE/.codex/skills/blender-production/scripts/inspect_asset.py')
def suelo_de_ayuda(k):
 a,x=np.mgrid[-11:12,-11:12];n=len(x)
 i=np.floor(POSE[k][0][0]/6)+x;j=np.floor(POSE[k][0][1]/6)+a
 pos=np.stack([6*i,6*j],2).reshape(-1,2)
 loc=taller(k,pos)
 pts0=np.c_[loc,altura_k(k,loc)]
 caras=[]
 for r in range(n-1):
  for col in range(n-1):
   q=r*n+col
   caras.extend([(q,q+1,q+n),(q+n,q+1,q+n+1)])
 return pts0.round(6),caras
def datos_modelo(root,k,pal):
 ruta=pal/'texturas'
 if not(ruta/'vidrio_ca.png').exists():
  f=PRIV/PBO
  with f.open('rb') as src:b=get(src,ind(f)['moskovski/vidrio_ca.paa'])
  a,_,_=mip(b)
  png(a,ruta,'vidrio_ca')
 for n in ('acera_co.png','acera_n.png','acera_r.png','camino_ca.png'):
  if not (ruta/n).exists():(ruta/n).hardlink_to(Z/'piso1/texturas'/n)
 m=construir(k,1)
 kk='K03'if k=='K01' else'K04'
 v=completar(kk,1)
 base=[('Terreno de apoyo',suelo_de_ayuda(k),(.099,.088,.054,1))]
 if k=='K01':
  from borde_calle_k import cotas
  a,b=cotas(1),cotas(-1)
  p=[];fa=[]
  for j,(iz,de) in enumerate(zip(a,b)):
   p.extend([iz-[0,0,1.52],iz,de,de-[0,0,1.52]])
   if j:
    for t in range(3):
     i=4*j+t
     fa.append([i-4,i-3,i+1,i])
  base.append(('Guía · perfil de la calle',(p,fa),(.069,.063,.051,1)))
  p=[[x,-19.364-.023*(x+12.015),h]for h in (-.58,3.54)for x in (-16.45,-7.59)]
  base.append(('Guía · frente de tienda',(p,[(0,2,3,1)]),(.16,.15,.123,1)))
 if k=='K02':
  u=np.array(read(E/'replanteo.json')['labio']);p=[];fa=[]
  for j,q in enumerate(u):
   p.extend([q,q+[0,-3.18,0],q+[0,-3.18,-1.7],q+[0,0,-1.7]])
   if j:
    i=j*4
    for a,b in [(0,1),(1,2),(2,3),(3,0)]:fa.append([i+a-4,i+b-4,i+b,i+a])
  i=(len(u)-1)*4
  fa.extend([[3,2,1,0],[i,i+1,i+2,i+3]])
  base.append(('Sección de andén existente',(p,fa),(.169,.146,.119,1)))
 q=m.bundle()
 capas={n:base_de(n)for n in sorted(set(q['info']['materiales'])|set(v.counts()['materiales']))}
 enlace={k:[(p,firma(archivo(p)))for p in pbr(k)]for k in capas if k in LIGA}
 save(root/k/'nivel1.json',dict(parcela=[*POSE[k][0],POSE[k][1],POSE[k][2]],centro=CEN[k],tris=q['info']['tris'],ayudas=base,
  caras=m.visual(),atlas=capas,juego=enlace,interprete=sys.executable,texturas=str(ruta),
  alrededores=v.visual(),centro_aux=PARCHE[kk],tris_aux=v.counts()['tris'],
  rutas=({'Cruce':[[0,-9.61,.21],[0,-6.882,0],[0,7.84,0],[0,10.48,-1.03]],'Servicio':[[-18.5,0,-.418],[-13.55,0,0],[10,0,0]]} if k=='K01'else
        {'Rampa a rampa':[[-23.5,0,-1.15],[-13.92,0,0],[13.92,0,0],[23.5,0,-1.21]],'Patio':[[0,9.12,-1.58],[0,5.92,0],[0,0,0],[-4.8,0,0],[-4.8,-7,0]],'Oficina':[[-7.2,0,0],[-7.2,5.09,0],[0,5.09,0]]})))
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
 ejecutar(args+['--python-exit-code','12','--python',str(F/'escena_k.py'),'--',str(stage),k,modo,*frames],modo)
 if modo=='abrir':
  for n in frames:
   h=read(stage/(n+'.json'))
   assert h['artifact_sha256']==sha(dest)and h['sha256']==sha(stage/(n+'.png'))
  if not (stage/'inspeccion.json').is_file():
   ejecutar(args+['--python-exit-code','12','--python',str(INS),'--','--scene','Kingisepp '+k,'--collection','Obra '+k,'--output',str(stage/'inspeccion.json')],'inspeccion')
  assert read(stage/'inspeccion.json')['saved_file_sha256']==sha(dest)
if __name__=='__main__':
 root=Z/sys.argv[1]
 a=sys.argv[2];k=sys.argv[3]
 if a in ('crear','previa'):datos_modelo(root,k,Z/'pal2')
 lanzar(root,k,a,sys.argv[4:])
