"""Comprueba el lecho de Pliussa con las láminas existentes y el relieve del WRP montado."""
from banco13 import V,D,WRP,get,sha,put,enc
from pathlib import Path
import os,sys,struct,hashlib
import numpy as np
import shapely as sh
W=Path(os.environ['BALTIC_W'])
H=W/'reviews/baltic-accesses-20261212'
X=D/'geo-pliussa13'
A=H/'geo-pliussa13'
sys.path.insert(0,str(A))
assert sha(A/'paso13.py')=='230644dc90c7ec3bf3eaaa169debe79bf00810b3b42cce5c13d40b6fefb0d1d8'
import paso13 as p
def wet_footprint(height):
 # Adaptación independiente del recorte de paso13.py líneas 48–87. Cuadrante local bajo el puente.
 assert sha(X/'contacto-cruces.json')=='7cdc9c86152fc5407a87eb4880769ba2d7c0e0fd29a3ce41ea9dbaa7927435b3'
 desc=get(X/'contacto-cruces.json')
 assert sha(X/'contacto-cruces.npy')==desc['water']
 xyz=np.load(X/'contacto-cruces.npy')
 surface=sh.polygons(xyz[:,:,::2])
 sel=sh.intersects(surface,sh.box(2050,5362.5,2062.5,5400))&(sh.area(surface)>1e-8)
 assert sel.any() and np.max(np.abs(xyz[sel,:,1]-2.45))<.001
 water=sh.union_all(surface[sel])
 def vertex(x,z):return np.array([x,z,float(height[2047-z//6,x//6])-2.45])
 cells=[]
 for z in range(5358,5400,6):
  for x in range(2046,2064,6):
   a,b,c,d=vertex(x,z+6),vertex(x+6,z+6),vertex(x+6,z),vertex(x,z)
   for tri in [(a,b,c),(a,c,d)]:
    poly=[]
    for l,r in zip(tri,tri[1:]+tri[:1]):
     if l[2]<=0:poly.append(l[:2])
     if (l[2]<0<r[2]) or (r[2]<0<l[2]):
      poly.append((l+(r-l)*(l[2]/(l[2]-r[2])))[:2])
    if len(poly)>2:cells.append(sh.Polygon(poly))
 return sh.intersection(sh.union_all(cells),water)
def classify(nm,height):
 shape=wet_footprint(height)
 found=[];samples=[];decks=[];donors=[]
 for (x,z),T,b,base in p.get_tiles(nm,164,164,429,433):
  assert T[:4]==(0x444e4156,12,x,z) and len(b)>=104+12*T[7]+32*T[6]
  for i,fl,ar,a,n,offset in p.polygons(T,b):
   assert len(a) in range(3,7) and len(set(a))==len(a)
   assert all(x*12.5<=u<=(x+1)*12.5 and z*12.5<=w<=(z+1)*12.5 for u,y,w in a)
   if z>431:
    if (fl,ar)==(17,2):donors.append([x,z,i])
    continue
   h=min(t[1] for t in a);high=max(t[1]for t in a)
   if h>7:
    decks.append([x,z,i]);continue
   poly=sh.Polygon(np.asarray(a)[:,::2])
   assert poly.is_valid and poly.area>0
   fraction=poly.intersection(shape).area/poly.area
   if fraction<=.01:continue
   flag=fl==1 and ar==1 and 2.4<h<2.8 and high<5.1 and fraction>.60
   row=dict(tile=[x,z],polygon=i,vertices=a,area_m2=poly.area,wet_share=fraction,offset=base+offset,flags=fl,area=ar,eligible=flag)
   if flag:
    assert b[offset+28:offset+32]==bytes((1,0,len(a),1))
    found.append(row)
   samples.append(row)
 return dict(wet_area_m2=shape.area,donors=donors,decks=decks,shapes=found,low_faces=samples)
def native():
 rec=get(V/'soportes15.json')
 assert rec['wrp']==WRP and rec['diferencia_m2']==0 and rec['alturas_sin_cambios']
 assert sha(V/'terrenoT.npy')==rec['terreno'] and sha(V/'obra04/certified.wrp')==WRP
 h=np.load(V/'terrenoT.npy')
 assert hashlib.sha256(h.tobytes()).hexdigest()==get(V/'obra04/relectura.json')['altura_sha']=='2ca83ed5a12f04e3b683a7f1192b59a805dc02861b7dae98dba8f0174d613a9b'
 return h
def check():
 f=X/'paso/clasificacion.json'
 assert sha(f)=='816a9a42515f91cd5584820a7c133f1234e5b29fd13df53e95cd77e4d6715d9e'
 ref=get(f)
 assert sha(p.nm)==ref['parent']
 measured=classify(p.nm,np.load(X/'altura.npy'))
 assert len(measured['shapes'])==6 and len(measured['decks'])==4 and len(measured['donors'])==2
 for a,b in zip(ref['shapes'],measured['shapes'],strict=True):
  assert (a['tile'],a['polygon'],a['offset'])==(b['tile'],b['polygon'],b['offset'])
  assert abs(a['wet_share']-b['wet_share'])<1e-7
 assert not classify(X/'paso/baltic_trial.nm',np.load(X/'altura.npy'))['shapes']
 print('Referencia reconocida y sin doble aplicación. Sobre las caras antiguas, solo diagnóstico')
 report(p.nm)
def report(nm):
 s=classify(nm,native())
 print('Elegibles',len(s['shapes']),'tablero',len(s['decks']),'agua de referencia',len(s['donors']))
 print([(v['tile'][1],v['polygon'],v['flags'],round(v['wet_share'],4),round(min(t[1]for t in v['vertices']),2),round(max(t[1]for t in v['vertices']),2)) for v in s['low_faces']if v['wet_share']>.25])
 return s
if __name__=='__main__':
 if len(sys.argv)==1:check()
 else:report(Path(sys.argv[1]))
