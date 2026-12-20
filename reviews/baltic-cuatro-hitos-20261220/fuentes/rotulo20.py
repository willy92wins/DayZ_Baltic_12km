"""Variante de Mgá sobre el MLOD V5. Solo se modifican superficies visibles."""
from campo20 import *
import io,copy,subprocess as sp
import py3d_frozen as py
IM=Path('C:/Program Files (x86)/Steam/steamapps/common/DayZ Tools/Bin/ImageToPAA/ImageToPAA.exe')
ORIGINAL=read(EV/'origen5.json')['archivos']['mga_ctc']
CARTEL='MGA_CTC\\data\\ctc_co.paa'
PANTALLA='MGA_CTC\\data\\panel_co.paa'
def guarda(m):
 b=io.BytesIO();m.write(b);return b.getvalue()
def letras(l,i):
 # Dividir en 5 columnas y dos filas soldadas. No se toca el atlas de origen.
 t=l.faces[i]
 assert t.texture==CARTEL and all(t not in q.faces for q in l.selections.values())
 orig=t.vertices[:]
 pos={tuple(2048*np.array(a.uv)):a.point_index for a in orig}
 assert list(pos)==[(3,1277),(2045,1277),(2045,1027),(3,1027)]
 assert len(set(v.normal_index for v in orig))==1 and not any(v.uv_sets for v in orig)
 p0,p1,p2,p3=np.array([v.point.coords for v in orig])
 def vert(x,y,u):
  v=copy.copy(orig[0])
  if (x,y)not in pos:
   point=copy.copy(v.point)
   point.coords=tuple(p0+(p1-p0)*((x-3)/2042)+(p3-p0)*((1277-y)/250))
   pos[x,y]=len(l.points);l.points.append(point)
  v.point_index=pos[x,y];v.uv=(u/2048,y/2048)
  return v
 franjas=[(3,1618,3,1618),(1618,1710,1972,2035),(1710,1778,1628,1696),(1778,1883,1867,1972),(1883,2045,1972,2045)]
 area=0
 for b in (0,1):
  y,h=(1277,1150)if b==0 else(1150,1027)
  for j,(x,r,u,w)in enumerate(franjas):
   if b==0:u,w=x,r
   f=t if b==j==0 else copy.copy(t)
   f.vertices=[vert(x,y,u),vert(r,y,w),vert(r,h,w),vert(x,h,u)]
   if f is not t:l.faces.append(f)
   area+=(r-x)*(y-h)
 assert area==2042*250 and len(pos)==18
def helechos(l,ord):
 ids=([19337,19369,19425],[10200,10232,10288])[ord]
 out=[]
 for j,(dx,dz)in zip(ids,[(.98,.60),(-2.90,.42),(1.93,.55)]):
  fs=set(l.faces[j:j+8]);assert all(f.texture.lower().endswith('c_fern_autumn_ca.paa')for f in fs)
  v={p.point_index for f in fs for p in f.vertices}
  assert not v.intersection(p.point_index for f in l.faces if f not in fs for p in f.vertices)
  for n in v:
   p=l.points[n];x,y,z=p.coords;p.coords=x+dx,y,z+dz
  a=np.array([l.points[n].coords for n in v])
  assert a[:,0].max()<6.7 or a[:,0].min()>9.8
  out.append([j,dx,dz,float(a[:,0].min()),float(a[:,0].max())])
 return out
def corregir(b,clas):
 m=py.P3D(io.BytesIO(b));antes=[code(guarda(l))for l in m.lods]
 tot=[];plantas=[]
 for j,l in enumerate(m.lods):
  if l.resolution>25:continue
  total=0
  for f in l.faces:
   if f.texture.lower()!=CARTEL.lower():continue
   if max(v.uv[1] for v in f.vertices)<.5:
    f.texture=PANTALLA
    for v in f.vertices:
     assert not v.uv_sets
     v.uv=v.uv[0],2*v.uv[1]
    total+=1
  tot.append(total)
  if clas=='mga_ctc':
   letras(l,[857,3,0,134][j])
   if j<2:plantas.append(helechos(l,j))
 assert tot==([2,15,1,0]if clas=='mga_ctc'else[17])
 raw=guarda(m);aux=py.P3D(io.BytesIO(raw))
 assert len(aux.lods)==len(m.lods)
 for j,l in enumerate(aux.lods):
  if l.resolution>25:assert code(guarda(l))==antes[j]
  assert all(0<=v.point_index<len(l.points)for f in l.faces for v in f.vertices)
  if l.resolution<=25:
   assert len({v.point_index for f in l.faces for v in f.vertices})==len(l.points)
   assert sum(f.texture==PANTALLA for f in l.faces)==tot[j]
 return raw,dict(pantallas=tot,helechos=plantas,resto_inalterado=antes[len(tot):])
def preparar(root):
 tmp=Path(os.environ.get('BALTIC_4_TMP',root))/'rotulo';tmp.mkdir(exist_ok=True,parents=True)
 img=tmp/'panel2_co.png';paa=tmp/'panel2_co.paa';ver=tmp/'relectura.png'
 assert sha(IM)=='0b786037fc708931bcc85088ba69648bcf57463bcf3b1d3a21a35f29b9c2344a'
 cmd=['node',str(F/'panel20.cjs'),str(img)]
 for op in [cmd,[str(IM),str(img),str(paa)],[str(IM),str(paa),str(ver)]]:
  if op!=cmd and Path(op[-1]).exists():continue
  sp.run(op,check=True,creationflags=sp.CREATE_NO_WINDOW)
 assert all(p.stat().st_size>10000 for p in (img,paa,ver))
 base=tmp/'original/MGA_CTC';d=root/'project/MGA_CTC'
 if not base.exists():base=Z/'autor/mga_ctc'
 datos={'fuente':{},'control':{},'img':sha(img),'lectura':sha(ver),'conversor':sha(IM)}
 for n,h in ORIGINAL['fuente'].items():
  b=(base/n).read_bytes();assert code(b)==h,n
  if n.lower()in ('mga_ctc.p3d','mga_equipos.p3d'):
   b,pr=corregir(b,Path(n).stem.lower())
   datos['control'][n]=pr
  outdata(d/n,b);datos['fuente'][n]=code(b)
 outdata(d/'data/panel_co.paa',paa.read_bytes())
 datos['fuente']['data/panel_co.paa']=sha(paa)
 outdata(root/'panel_co.png',img.read_bytes())
 print('Paneles y vegetación',list(datos['control']),flush=True)
 save(root/'variante.json',datos)
if __name__=='__main__':preparar(Z/sys.argv[1])
