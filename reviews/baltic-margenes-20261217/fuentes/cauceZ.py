from ribete import *
from ordenY import comprobar
from entrega import medida,espacio
ZROOT=D/'Z'
K=16819847
U=16830688
# Una marca de terreno mucho más fina en el brazo oriental y un resguardo algo mayor
# en el occidental, donde la pendiente del agua varía dentro de pequeñas celdas.
guardas={'Union':.000161,'Lado':.000213}
def margen(n):
 if n not in guardas:return sobre(n)
 return sobre(n,guardas[n],ajustar=True)
aporte.costra=margen
taller.bajas[K]=(5893.19,1227.21,4.59,2.4)
parches['Punta']=(U,'ZHEL',.1,[(1435.11,1161.1,1.34,.74,0.)])
taller.grupos['Punta']=[(1434.70,1161.08,.77,.53,8),(1435.32,1160.59,.48,.42,6),(1436.09,1161.22,.28,.59,6)]
def vegetal(i,h,p):
 if i==U:
  mt=taller.matas('Punta',h,p);assert mt['grupos']>=12
  return dict(punta=mt,resguardos_minimos=guardas,adicional_curvatura_max=.00103)
 assert i==K
 # La agrupación en el meandro aparece cuadrada al proyectarse sobre el agua de fondo.
 # Inclinar levemente las puntas y estrechar la parte alta de cada mata, sin tocar las raíces.
 x,z,u,v=taller.bajas[K]
 xyz0=points(h)+p
 plantas=[f for f in h.faces if 'c_grassdry'in f.texture]
 cambios0=[];usados=set()
 for j in range(0,len(plantas),4):
  indices=sorted({pv.point_index for s in plantas[j:j+4]for pv in s.vertices})
  assert len(indices)==4 and not usados.intersection(indices)
  usados.update(indices)
  raiz=xyz0[indices[:2]].mean(0)
  r=np.hypot((raiz[0]-x)/u,(raiz[2]-z)/v)
  if r>=1.:continue
  t=fade((1-r)/.41)
  l=.5+.5*np.cos(8.81*raiz[0]+5.13*raiz[2])
  cima=xyz0[indices[2:]].mean(0)
  a=cima.copy()
  a[1]=raiz[1]+(cima[1]-raiz[1])*(1.-t*(.09+.18*l))
  a[0]+=.025*t*np.cos(raiz[2]*8.29);a[2]+=.022*t*np.cos(raiz[0]*9.27)
  for k in indices[2:]:
   q=a+(xyz0[k]-cima)*(1.-t*(.33+.21*l))
   h.points[k].coords=tuple(q-p)
  cambios0.append(float(a[1]-raiz[1]))
 assert len(cambios0)>80
 return dict(puntas=len(cambios0),alturas=np.percentile(cambios0,[0,50,100]).tolist(),raices='conservadas')
def copia(origen,destino):
 assert origen.is_file()and origen.resolve().is_relative_to(YROOT)
 assert destino.resolve().is_relative_to(ZROOT)and not destino.is_symlink()
 destino.parent.mkdir(parents=True,exist_ok=True)
 if not destino.exists():os.link(origen,destino)
 assert destino.samefile(origen)
def genera():
 espacio(429<<20)
 for f in (YROOT/'v3').rglob('*'):
  if f.is_file():copia(f,ZROOT/f.relative_to(YROOT))
 for name in (mask,mat,mat.replace('.rvmat','_arena.rvmat'),mat.replace('.rvmat','_ribera.rvmat')):
  put(ZROOT/'project'/name,(YROOT/'project'/name).read_bytes())
 for i in [K,U]:
  if not (ZROOT/f'reglas/{i}.json').exists():taller.realiza(i,ZROOT,vegetal)
  print(i,list(read(ZROOT/f'reglas/{i}.json')['detalles'].keys()),flush=True)
def unir():
 relaciones={}
 for i in (K,U):
  nombre=Path(model(i)).name
  path=ZROOT/'native/output'/nombre
  a=odol(i);b=od.ODOL.from_bytes(path.read_bytes(),strict=True)
  comprobar(a,b)
  relaciones[str(i)]=dict(mlod=sha(ZROOT/'project/tramos'/nombre),odol=sha(path),origen='Z',contacto_igual=True)
 prev=read(YROOT/'piezas.json')
 for k,v in prev.items():
  if int(k)==U:continue
  nombre=Path(v['modelo']).name
  for tag in ('native/output','project/tramos'):
   copia(YROOT/tag/nombre,ZROOT/tag/nombre)
  copia(YROOT/f'reglas/{k}.json',ZROOT/f'reglas/{k}.json')
  relaciones[k]=dict(mlod=v['mlod'],odol=v['despues'],origen='Y',contacto_igual=True)
 save(ZROOT/'seleccion.json',relaciones)
 print('Mismos modelos de Y',len(relaciones)-2,'dos compilados leídos',flush=True)
def verifica():
 m0=read(YROOT/'piezas.json')
 m=read(ZROOT/'seleccion.json')
 # Mismas comprobaciones de compilación y muestreo que en Y. Reusar sólo resultados idénticos.
 reg0=read(YROOT/'margenes.json')
 for k,i in m.items():
  n=Path(model(int(k))).name
  assert sha(ZROOT/'native/output'/n)==i['odol']and sha(ZROOT/'project/tramos'/n)==i['mlod']
  if i['origen']=='Y':assert i['odol']==m0[k]['despues'] and i['mlod']==m0[k]['mlod']
  else:
   r,g=cotejoX.verifica(int(k),ZROOT)
   m0[k]=r
   if int(k)==U:
    for sitio in guardas:
     reg0[sitio]=cotejoX.control(sitio,g);gc.collect()
 save(ZROOT/'piezas.json',m0);save(ZROOT/'margenes.json',reg0)
 print('memoria y contacto conservados',len(m0),round(medida()/2**30,3))
if __name__=='__main__':
 op=sys.argv[1]
 if op=='modelos':genera()
 elif op=='bin':
  assert len(list((ZROOT/'project/tramos').glob('*.p3d')))==2
  taller.native(ZROOT)
 elif op=='unir':unir()
 elif op=='control':verifica()
 else:raise ValueError(op)
