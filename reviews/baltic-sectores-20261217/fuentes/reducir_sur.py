from agrupar_solidos import *
import saba_descarga as sd
def leer_partes(p):
 with np.load(p)as z:
  q=z['pts'].copy();ii=z['tri'].copy();b=z['sup'].copy();g=z['orden'].copy()
  sel=z['sel'];a=0;f=0;i=0
  assert np.array_equal(np.sort(g),np.arange(len(sel)))
  for v,c,delta,ng in zip(z['nv'],z['nf'],z['delta'],z['ng']):
   u=q[a:a+v];faces=ii[f:f+c];top=b[f:f+c]
   # Margen de redondeo de 4 micras, por debajo de un centímetro incluso en el peor caso.
   dz=max(0.,delta-.000038)
   assert dz<.008
   u[:,1]+=(delta-dz)
   yield u,faces,top,dz,sel[g[i:i+ng]]
   a+=v;f+=c;i+=ng
  assert a==len(q)and f==len(ii)==len(b) and i==len(g)
def sombras(base,destino,src,n,fila):
 buf=(base/'project/rail'/n).read_bytes();assert code(buf)==fila['mlod']
 m=ff.py.P3D(io.BytesIO(buf))
 fp=io.BytesIO();m.write(fp);assert buf==fp.getvalue()
 vis,g,mem,rw=m.lods
 org=np.array(fila['origen'])
 largo=len(g.selections)
 old=len(g.faces)
 k=ff.py.LOD();k.properties.update(g.properties);k.resolution=g.resolution
 m.lods[1]=k
 if 'pasarela' in fila:
  dummy=ff.py.P3D();dummy.lods=[ff.py.LOD(),k,ff.py.LOD(),ff.py.LOD()]
  pm.fabricar(dummy,org,param[fila['pasarela']])
 elif 'cantos' in fila:
  # Conservar también los 37 volúmenes de los cantos orientados en la caída.
  rocas=sd.serie()[-1];assert len(rocas)==fila['cantos']==37
  for p,idx,_,vr,_ in rocas:
   v=volumen(k,p-org,idx,len(k.selections)+1);assert abs(vr-v)<.00001
 especiales=len(k.selections)
 partes=list(leer_partes(src/(n+'.npz')))
 assert sum(len(v[-1])for v in partes)+especiales==largo
 errors=[];tot=0
 for u,tri,top,dz,sel in partes:
  p=u-org
  assert np.max(np.abs(p[:,::2]))<80
  # Cada volumen ha de ser realmente convexo a la precisión de los vértices almacenados.
  q=p.astype('f').astype(float)[tri]
  nor=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0])
  norma=np.linalg.norm(nor,axis=1);assert np.min(norma)>.0000001
  dist=(p[None,:,:]-q[:,:1])@(nor/norma[:,None])[:,:,None]
  assert np.min(dist)>-.0008,(n,dist.min(),norma.min())
  errors.append(float(np.min(dist)))
  tot+=volumen(k,p,tri,len(k.selections)+1)
 assert len(k.selections)<500
 fp=io.BytesIO();m.write(fp);pa=put(destino/'project/rail'/n,fp.getvalue())
 stat=dict(antes=largo,actual=len(k.selections),caras_antes=old,caras_despues=len(k.faces),max_ajuste=max(v[3]for v in partes),p50_ajuste=np.median([v[3]for v in partes]),otros=especiales,volumen=tot,convexidad=min(errors),estructura=sha(src/(n+'.npz')))
 return {**fila,'mlod_inicial':fila['mlod'],'mlod':sha(pa),'colisiones':stat}
def recursos(base,root,saba):
 dest=read(base/'texturas.json')['archivos']
 for ruta,pin in dest.items():
  b=(base/'project'/ruta).read_bytes();assert code(b)==pin;put(root/'project'/ruta,b)
 for sub in ['texturas.json']+(['mezcla.json','terreno.npy','salida.npz','control.json']if saba else ['S13d-mezcla.json','S14b-mezcla.json','S13d-fuente.npz','S14b-fuente.npz']):
  put(root/sub,(base/sub).read_bytes())
 for p in (base/'pesos').iterdir():
  if p.is_file():put(root/'pesos'/p.name,p.read_bytes())
def generar(tag,raiz,sol):
 base=D/tag;root=D/raiz
 saba=tag.startswith('saba')
 recursos(base,root,saba)
 data=read(base/('obra.json'if saba else 'fuentes.json'))
 for n,f in data['objetos'].items():
  a=sombras(base,root,D/sol,n,f)
  data['objetos'][n]=a;v=a['colisiones']
  print(n,v['antes'],v['actual'],round(v['max_ajuste'],6),flush=True)
 save(root/'fuentes.json',data)
 if not(root/'native.log').exists():compilador(root)
 assert 'PerfWarning: Way too much components'not in(root/'native.log').read_text(encoding='utf8',errors='ignore')
 print('Compilado con menos de 500 piezas por modelo',tag,len(data['objetos']),flush=True)
if __name__=='__main__':generar(*sys.argv[1:])
