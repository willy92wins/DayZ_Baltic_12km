from pathlib import Path
import sys,os,hashlib,json
import numpy as np
J=Path(os.environ['BALTIC_J']);Z=J/'viales';V=Path(os.environ['BALTIC_V0']);W=Path(os.environ['BALTIC_W']);H=Path(os.environ['BALTIC_H']);A=Path(os.environ['BALTIC_NEW']);O=V.parents[1]/'outputs';D=V.parent;F=D/'ferrocarril';T=H/'geo-pliussa13';X=D/'geo-pliussa13';read=lambda p:json.loads(Path(p).read_bytes());sha=lambda p:hashlib.file_digest(Path(p).open('rb'),'sha256').hexdigest()
from aforo import rawscene, vv, world, pbo_table, parse
from insumos import od, sh, sha
from collections import Counter
import scipy.ndimage as nd
import struct
B=V/'mundo04'
wrp=B/'certified.wrp'
edit=B/'baltic_trial.wrp'
final=read(O/'Baltic-Final.json')
pbos=[V/f for f in final['archivos'] if not f.startswith('narva')]+[Z/'mundo04/final/narva_trial.pbo']
cat=read(F/'base.json')['names']+[world+'/rail/'+q['name']+'.p3d' for q in read(F/'mundo01/modelos.json')]+[world+'/via/'+q['name']+'.p3d' for q in read(B/'modelos.json')]
h=np.load(V/'suelo.npy')
atlas=read(V/'atlas.json')
def save(p,v):
 Path(p).write_text(json.dumps(v,ensure_ascii=False,indent=2,default=lambda x:x.tolist()),encoding='utf8')
def pisos(t):
 b=t[:-1,1:];c=t[1:,:-1];a=t[:-1,:-1];d=t[1:,1:]
 return np.maximum(np.hypot(a-b,d-b),np.hypot(a-c,d-c))
def suelo(t,x,z):
 u=np.clip(x/6.,0,2046.9999999);v=np.clip(2047.-z/6.,0,2046.9999999)
 i,j=v.astype(int),u.astype(int);v=v-i;u=u-j
 return t[i,j]*(1-np.maximum(u,v))+t[i+1,j+1]*np.minimum(u,v)+t[i+1,j]*np.maximum(v-u,0)+t[i,j+1]*np.maximum(u-v,0)
def escena(f=wrp):
 return rawscene(f,cat)
if __name__=='__main__':
 assert sha(wrp)==final['mundo']
 for p in pbos:
  assert sha(p)==final['archivos'][p.name]
  with p.open('rb') as f:
   _,e,props=pbo_table(f,p.stat().st_size)
   print(p.name,len(e),str(props)[:110],next(k for k in e if k.endswith('p3d')))
 info,m,_,_,_=escena()
 assert np.array_equal(info['heights'],h)
 print(m.dtype,m['ids'].min(),m['ids'].max(),m['model'].min(),len(info['names']))
 print(Counter('/'.join(n.split('/')[:2]) for n in info['names']).most_common(21))
 print([k for k in info['names']if 'water' in k][:4])
 print(str(atlas['reserve'])[:160],str(atlas['existing'])[:115])
 for p in [F/'firmes.npy',V/'rueda04.npy',F/'water.npy',X/'altura.npy']:
  arr=np.load(p,mmap_mode='r')
  print(p.name,arr.shape,arr.dtype,str(arr[0])[:80])
 print(read(B/'inputs.json')['cmd'])
