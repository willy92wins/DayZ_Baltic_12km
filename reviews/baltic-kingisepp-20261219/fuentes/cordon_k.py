"""Cable bobinado por relieve en vez de un tubo distinto por cada espira.
Se retiran de la carga del juego las láminas de respaldo exclusivo de Blender."""
from material_k import *
from pasta_k import emitir
def cuerda(dest):
 DIM['devanado']=(1024,512)
 v,u=np.mgrid[0:512,0:1024].astype('f')
 a=u/1024.;b=v/512.
 # 18 espiras en 26 cm, cada una con cableado de tres cabos y dos hebras vistas.
 ran=2*np.pi*18*b
 cab=2*np.pi*(44*a+36*b-.22*np.sin(ran))
 reg=np.random.default_rng(87322)
 q=reg.standard_normal(u.shape)
 mota=np.sin(18.8496*a-12.5664*b)+np.sin(75.3982*(a+b))+.26*np.cos(100.531*a)
 surco=np.maximum(0,(np.cos(ran)+.32)/1.32)
 tre=np.cos(cab)
 z=1.96*surco**.66+.23*tre+.046*np.sin(3*cab+ran)+.041*q
 c=22.+mota*3.+q*4.4+surco*24.+tre*5.7
 ox=np.maximum(0,mota-.99)*7
 co=np.stack([c+ox,c+.7+ox*.29,c+.33-ox*.45],2)
 emitir('devanado',co,z,np.clip(.46+.21*(1-surco)+.07*mota,.31,.89),np.clip(34+surco*68+8*q-ox*3,11,125),dest,1.15)
def acabado(raiz,src,pal):
 db=read(src/'materia.json')
 dest=raiz/'materiales';cfg=raiz/'texto'
 for q in (dest,cfg):q.mkdir(parents=True,exist_ok=True)
 respaldos=('ladrillo','lonja')
 for k in respaldos:
  db['mat'].pop(k)
  for n in ('co','nohq','smdi'):db['paa'].pop(k+'_'+n)
 for carpeta,subgrupo,suf in [(dest,'mat','.rvmat'),(dest,'paa','.paa'),(cfg,'mat','.rvmat')]:
  for n in db[subgrupo]:
   p=carpeta/(n+suf);a=src/carpeta.name/p.name
   if not p.exists():p.hardlink_to(a)
   assert p.samefile(a)
 d=pal/'texturas'
 cuerda(d)
 for t in ('co','nohq','smdi','n','r'):
  a=d/('devanado_'+t+'.png')
  db['src'][a.name]=sha(a)
  if t not in ('n','r'):db['paa'][a.stem]=compilar(a,dest)
 x=cfg/'devanado.rvmat';y=dest/x.name
 tex=texto('devanado').replace(DIR_ANTES.encode(),DIR.encode()).replace(b'color(1,1,1,1,AS)',b'color(0,1,1,1)').replace(b'forcedDiffuse[]={0,0,0,0}',b'forcedDiffuse[]={0,0,0,1}')
 put(x,tex)
 if not y.exists():convertir(x,y)
 db['mat']['devanado']=dict(bin=sha(y),cpp=sha(x))
 db['respaldo_solo_blender']=respaldos
 assert len(db['mat'])==16 and len(db['paa'])==10
 save(raiz/'materia.json',db)
 print('Referencias DZ',len(db['referencias']),'PAA',len(db['paa']),'RVMAT',len(db['mat']))
if __name__=='__main__':acabado(*(Z/n for n in sys.argv[1:4]))
