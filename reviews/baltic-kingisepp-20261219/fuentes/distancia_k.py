"""Una única lámina de autor para superficies lejanas. Las fuentes de detalle no se redistribuyen."""
from paleta_k import BANDA,DIM
from revestir_k import base_de,LIGA
import numpy as np
from pathlib import Path
CORTES={'ladrillo':(0,512),'lonja':(512,1024),'taller':(1024,2048)}
GAMAS={'ocre':(161,149,133),'rojo':(117,84,66),'cal':(157,156,151),'zincK':(96,99,96),
 'terrazoK':(132,132,126),'muelleK':(141,140,132),'sillarK':(137,134,126),
 'maderaK':(104,95,84),'puertaK':(88,119,124),'colaK':(83,77,69),'hierroK':(67,58,51)}
def reducir(m):
 if m.lod<2:return m
 vistas=[]
 for g,k,p,u in m.faces:
  b=base_de(k)
  usar=b in CORTES and (m.lod>=3 or (m.lod==2 and k in ('hormigon','forja','base_muro','porton','tablon','taller')))
  if not usar:vistas.append((g,k,p,u));continue
  t=m.respaldo[id(u)]if k in LIGA else u
  y,Y=CORTES[b]
  v=np.stack([t[:,0],(y+np.clip(t[:,1],.004,.996)*(Y-y))/2048.],1)
  vistas.append((g,'distancia',p,v))
 m.faces=vistas
 return m
def tela(raiz,src,pal):
 from material_k import read,sha,DIR,compilar,put,convertir,save,texto
 from PIL import Image
 db=read(src/'materia.json')
 dest=raiz/'materiales';cfg=raiz/'texto'
 for q in (dest,cfg):q.mkdir(parents=True,exist_ok=True)
 for carpeta,subgrupo,suf in [(dest,'mat','.rvmat'),(dest,'paa','.paa'),(cfg,'mat','.rvmat')]:
  for n in db[subgrupo]:
   p=carpeta/(n+suf);a=src/carpeta.name/p.name
   if not p.exists():p.hardlink_to(a)
   assert p.samefile(a)
 d=pal/'texturas'
 atlas=np.zeros((2048,1024,3),np.uint8)
 for k,(a,b)in CORTES.items():
  g=d/(k+'_co.png')
  assert sha(g)==db['src'][g.name]
  with Image.open(g) as im:
   arr=np.array(im.resize((1024,b-a),Image.Resampling.LANCZOS).convert('RGB')).astype('f')
  for t,(at,u,v,r,h)in BANDA.items():
   if at!=k or t not in GAMAS:continue
   j=round(u*(b-a)/4096);J=round(v*(b-a)/4096)
   q=arr[j:J];q[:]=q-q.mean(axis=(0,1))+GAMAS[t]
  atlas[a:b]=np.clip(arr,0,255).astype('uint8')
 p=d/'distancia_co.png'
 if not p.exists():
  with p.open('xb')as f:Image.fromarray(atlas).save(f,format='PNG')
 else:
  with Image.open(p)as img:assert np.array_equal(np.array(img),atlas)
 DIM['distancia']=(1024,2048)
 db['src'][p.name]=sha(p)
 db['paa']['distancia_co']=compilar(p,dest)
 x=cfg/'distancia.rvmat';y=dest/x.name
 tex=texto('calado').replace(b'color(1,1,1,1,AS)',b'color(0,1,1,1)').replace(b'forcedDiffuse[]={0,0,0,0}',b'forcedDiffuse[]={0,0,0,1}').replace(b'specular[]={1,1,1,1}',b'specular[]={0.14,0.14,0.14,1}')
 put(x,tex)
 if not y.exists():convertir(x,y)
 db['mat']['distancia']=dict(bin=sha(y),cpp=sha(x))
 save(raiz/'materia.json',db)
 print('Referencias DZ',len(db['referencias']),'PAA',len(db['paa']),'RVMAT',len(db['mat']))
if __name__=='__main__':
 import sys
 from material_k import Z
 tela(*(Z/n for n in sys.argv[1:4]))
