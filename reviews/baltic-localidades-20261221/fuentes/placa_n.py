"""Prolongación de la única instancia del agua de Síverski. Material de estanque y contacto iguales al original."""
from cauce_n import *
from paquete_n import pack,cargar_w
import hashlib,subprocess as sp
import lecho_n as fondo
import huerta_n as segunda
import margenes_n as mg
from ribera_n import terreno_sv
AUT=F.parents[2]/'tools/water/pond_author_v31.py'
assert sha(AUT)=='798fc34645c9d913b60e853a8cf6a0edbf1c4db3cc9b5fb3958191fe77b91767'
sys.path.insert(0,str(AUT.parent))
import pond_author_v31 as p31
OID=16821014
ARCHIVO='baltic_water_v30.pbo'
OBJETO='p31_67dc6e779f1b9b63.p3d'
MODELO='baltic_water_v30/'+OBJETO
PIN='de166bd86cadf7fcb341b71293e95ce7ba9f0d35d95d6b517fa8395873b6f311'
def pose():
 w=cargar_w('zona02')
 assert code(w.buf)==E0
 a,=w.obj[w.obj['ids']==OID]
 assert w.n[a['model']]==MODELO and np.sum(w.obj['model']==a['model'])==1
 mat=a['matrix'].reshape(4,3).astype(float)
 assert np.array_equal(mat[:3],np.eye(3))and np.array_equal(mat[3],[7941.,NIVEL,6792.])
 return mat
def caras(b,mat,lecho=False):
 ob=fm.od.ODOL.from_bytes(b,strict=True)
 assert not ob.lod_errors and ob.version==56 and len(ob.lods)==4
 a,geo,mem,u=ob.lods
 assert p31.VIS_MAT.encode() in b
 assert set(a.textures)==({p31.VIS_TEX,fondo.PIEDRA} if lecho else {p31.VIS_TEX})
 assert set(u.textures)==({p31.ROAD_TEX,fondo.SUELO} if lecho else {p31.ROAD_TEX})
 assert bool(geo.faces)==lecho and not mem.faces and abs(u.resolution-3e15)<1e9
 face=recuperar(R51,'c706aa6617bd8a4bc9df7f1119fbbc6d56504365275a6fd7fe3f2dad5542ac8b',('face',),np=np,pairwise=itertools.pairwise,xyz=lambda v:np.asarray(fm.xyz(v)))['face']
 d,c=face(a,mat,'vista'),face(u,mat,'agua')
 if lecho:
  assert fondo.ARENA.encode()in b and dict(geo.named_properties)['class']=='pond'
  va,ga=face(a,mat,'gravaV'),face(u,mat,'grava')
  assert len(d)+len(va)==len(a.faces)==len(u.faces)==len(c)+len(ga)
  assert len(d)==len(c)and len(ga)==len(va)>0
  return (c,d),(va,ga),geo
 assert len(d)==len(a.faces)==len(u.faces)==len(c)
 return c,d
def orientar(t):
 d=t.copy();u=d[:,1]-d[:,0];v=d[:,2]-d[:,0];s=u[:,0]*v[:,2]-u[:,2]*v[:,0]
 assert abs(s).min()>1e-5
 d[s<0]=d[s<0,::-1]
 return d
def cotejar(a,b):
 def orden(t):return np.array(sorted(tuple(sorted(tuple(x)for x in q))for q in t))
 assert len(a)==len(b)
 err=float(abs(orden(a)-orden(b)).max())
 assert err<.0001 and abs(b[:,:,1]-NIVEL).max()<.00001
 return err
def previsto(mat):
 old=contenido(*capas.fuente(MODELO))
 assert code(old)==PIN and set(EXT)=={OID}
 fis,vis=caras(old,mat)
 assert len(fis)==52 and cotejar(fis,vis)<1.e-6
 extra=anadir()
 assert huella(fis).intersection(huella(extra)).area<.001
 assert huella(fis).distance(huella(extra))<.0001
 t=orientar(np.concatenate([fis,extra]))
 assert len(t)==78 and np.all(t[:,:,1]==NIVEL)
 assert abs(huella(t).area-huella(fis).area-huella(extra).area)<.001
 return t
def dibujar(root,mat,t):
 local=t-mat[3]
 modelo=p31.build_model(local.tolist(),huella(local).bounds,local.tolist())
 modelo.lods[1].properties['autocenter']='0'
 # Las cuatro anclas de tamaño son simétricas y carecen de caras. La matriz del mundo se conserva.
 fondo.preparar(p31.py3d,modelo,mat,terreno_sv()[0])
 extent=mg.add_mesh(p31.py3d,modelo,mat,mg.NORTE,1.125)
 assert extent[0]<87. and extent[2]<55. and extent[1]<3.
 segunda.normales(modelo.lods[1])
 for lod in (modelo.lods[0],modelo.lods[2]):
  if lod.resolution==1.e15:lod.points.clear()
  for sign in [(-1,-1,-1),(-1,1,1),(1,1,-1),(1,-1,1)]:
   point=p31.py3d.Point();point.coords=tuple(extent*sign);lod.points.append(point)
 b=io.BytesIO();modelo.write(b)
 return outdata(root/'project'/MODELO,b.getvalue())
def compilar(root,src):
 p=root/'project';out=root/'native';r=out/'resources/water'
 sec.vinculos(p)
 for nombre,pin in [('riberas51_arena.rvmat','1d8da1bc08cb785a2684f915886fefadae50d124d31c434e868c046023b2f3d0'),
  ('riberas51.rvmat','e2b23ad6602699858c578813e0f839d74fb9675dc31de0c12c7b72dc8c58ccaf'),
  ('riberas51_mask.paa','1c830512608f6351c6788b85dcbbc3e4ffd82bce8eb52f5f8acda2f4450c74bf')]:
  nom=WORLD+'/streams/data/'+nombre
  b=contenido(*capas.fuente(nom))
  assert code(b)==pin
  outdata(p/nom,b)
 r.mkdir(parents=True,exist_ok=True)
 (out/'output').mkdir(parents=True,exist_ok=True)
 cmd=sec.cc.directory_command(p,out,src)
 cmd[6]='-textures='+str(r);cmd[-1]='*.p3d'
 assert sha(cmd[0])==sec.PINBIN and set(src.parent.glob('*.p3d'))=={src,p/segunda.MODELO2,p/mg.MODELO3}
 dst=out/'output'/OBJETO
 if not dst.exists():
  with (out/'native.log').open('wb') as log:
   c=sp.run(sec.cc.raw_command(cmd),cwd=p,executable=cmd[0],stdin=sp.DEVNULL,stdout=log,stderr=sp.STDOUT,creationflags=sp.CREATE_NO_WINDOW)
  assert c.returncode==0
 registro=(out/'native.log').read_text('latin1')
 fallos=[l for l in registro.splitlines()if re.search('Too many vertices|Material not loaded|Loading of model .*failed|^Error:',l,re.I)]
 assert not fallos,fallos[:5]
 assert dst.stat().st_size>1000 and (dst.parent/Path(segunda.MODELO2).name).stat().st_size>1000
 return dst
def empaquetar(root,src,seg,ter):
 original=BASE/ARCHIVO;destino=root/ARCHIVO
 assert sha(original)==M['archivos'][ARCHIVO]
 h,ta,pref=pack.table(original)
 assert len(ta)==5367 and pref['prefix']+'/'+OBJETO==MODELO
 reemplazar={OBJETO:src,seg.name:seg,ter.name:ter}
 pin={OBJETO:PIN,seg.name:segunda.PIN2,ter.name:mg.PIN3}
 cabe=pack.cabecera(h,ta,reemplazar,{})
 datos=original.read_bytes()
 assert datos[-21:]==b'\0'+hashlib.sha1(datos[:-21]).digest()
 nuevo=bytearray(cabe);pos=len(h)
 for n,ruta in sorted(reemplazar.items(),key=lambda g:ta[g[0]].offset):
  old=ta[n]
  assert code(datos[old.offset:old.offset+old.size])==pin[n]
  assert pos<=old.offset
  nuevo.extend(datos[pos:old.offset])
  nuevo.extend(ruta.read_bytes());pos=old.offset+old.size
 nuevo.extend(datos[pos:-21]);blob=bytes(nuevo)
 outdata(destino,blob+b'\0'+hashlib.sha1(blob).digest())
 check=destino.read_bytes()
 hh,tb,pr=pack.table(destino)
 assert hh==cabe and pr==pref and list(tb)==list(ta)
 assert check[-21:]==b'\0'+hashlib.sha1(check[:-21]).digest()
 rest=hashlib.sha256()
 for n,v in ta.items():
  ot=tb[n];cop=check[ot.offset:ot.offset+ot.size]
  if n in reemplazar:assert code(cop)==sha(reemplazar[n])
  else:
   assert cop==datos[v.offset:v.offset+v.size]
   rest.update(cop)
 return dict(archivo=ARCHIVO,pbo=code(check),pbo_anterior=code(datos),conservados=len(ta)-len(reemplazar),conjunto=rest.hexdigest())
def hacer(nombre):
 assert nombre.startswith('placa')and nombre[5:].isdigit()
 root=T/nombre
 mat=pose();t=previsto(mat)
 src=dibujar(root,mat,t)
 print('Fuente',sha(src),len(t),flush=True)
 m2=segunda.fuente(p31.py3d,root)
 m3=mg.modelo(p31.py3d,root)
 print('Fuentes de la huerta y el vivero',sha(m2),sha(m3),flush=True)
 binary=compilar(root,src)
 bin2=binary.parent/m2.name
 bin3=binary.parent/m3.name
 hu=segunda.verificar(bin2.read_bytes());hu['source']=sha(m2)
 marg=mg.comprobar(bin3.read_bytes());marg['source']=sha(m3)
 placas,grava,geo=caras(binary.read_bytes(),mat,True)
 check=[cotejar(t,layer)for layer in placas]
 datos,bordes=mg.recodo(terreno_sv()[0],grava,geo,mat)
 v=empaquetar(root,binary,bin2,bin3)
 v.update(margen=marg,orillas=bordes)
 hu['pose']=[*np.eye(3).tolist(),hu['puesto']];v['huerta']=hu
 v.update(lecho=datos,carpeta=nombre,modelo=MODELO,oid=OID,pose=mat,antes=52,ahora=len(t),altura=NIVEL,
  anterior=PIN,source=sha(src),compiled=sha(binary),error=check,extension=EXT[OID],autor=sha(AUT),compilador=sec.PINBIN)
 save(root/'placa.json',v)
 print(v)
if __name__=='__main__':hacer(sys.argv[1])
