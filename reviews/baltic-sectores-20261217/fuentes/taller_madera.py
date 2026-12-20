from pasarelas import *
def obras_base():
 return {n:(D/o,v)for o in ('embarque2','paso2','pasosVia1')for n,v in read(D/o/'obra.json')['objetos'].items()}
def piezas_taller():
 r = obras_base()
 piezas=read(F/'via01/objetos.json')
 L={k:max(int(p['end'])for p in piezas if p['line']==k)for k in sorted({p['line']for p in piezas})}
 lista={};diferencias=[]
 for p in piezas:
  n=p['name']+'.p3d';b=p['line']
  parada=[v['name']for v in stops if v['line']==b and v['start']<p['end']and p['start']<v['end']]
  ultimo=b!='Vuelta' and (not p['start'] or p['end']==L[b])
  if n in r or (not ultimo and not parada):continue
  ruta=world+'/rail/'+n
  path=F/'via01/project'/ruta
  actual=code(recurso(ruta));prev=sha(F/'via01/native/output'/n)
  if actual!=prev:diferencias.append((n,p['id'],b,actual[:8],prev[:8],parada));continue
  lista[n]=(path,dict(ruta=ruta,estaciones=parada,cabecera=ultimo,anterior=actual,id=p['id'],mlod=sha(path)))
 print('originales y adicionales',len(r),len(lista),'otras revisiones',diferencias,flush=True)
 for n,(dir0,v) in r.items():
  p=dir0/'project/rail'/n;assert sha(p)==v['mlod']
  lista[n]=(p,v)
 return lista
def ver():
 mods=piezas_taller()
 print('cubiertas',sorted(set(v for _,a in mods.values()for v in a.get('estaciones',[]))))
 print(ff.py.__file__)
 for n,(p,v)in mods.items():
  if n not in obras_base():continue
  o=ff.py.P3D(io.BytesIO(p.read_bytes()))
  for j,l in enumerate(o.lods):
   if j>=len(o.lods)-3:break
   caras=[f for f in l.faces if f.texture==tablones]
   if not caras:continue
   f=caras[0];uv=np.asarray([u.uv for u in f.vertices]);pos=np.array([l.points[z.point_index].coords for z in f.vertices])
   print(n,j,len(caras),uv.round(2).tolist(),leng(np.diff(pos,axis=0)).round(2).tolist(),flush=True)
   if n.startswith('blt_00'):break
if __name__=='__main__':ver()
