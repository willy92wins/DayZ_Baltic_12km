from contacto import *
import ast
def lector_modelos():
 n=J/'fuentes/vanilla.py'
 assert sha(n)=='c706aa6617bd8a4bc9df7f1119fbbc6d56504365275a6fd7fe3f2dad5542ac8b'
 funcs=[a for a in ast.parse(n.read_text(encoding='utf8')).body if isinstance(a,ast.FunctionDef)and a.name in ('face','materialize')]
 sc=dict(np=np,pairwise=pairwise,xyz=xyz,od=od,children={},data=recurso)
 exec(compile(ast.Module(funcs,[]),str(n),'exec'),sc);return sc['materialize']
def leer():
 materializar=lector_modelos()
 keys=np.array([('/streams/'in n or n.startswith(('baltic_stream_pilot','dz/water'))) for n in ns])
 ix=np.flatnonzero(keys[ob['model']]);c=xy(ob[ix])
 order=np.argsort(ob['model'][ix],kind='stable')
 pil=keys.copy()
 mapa=[];cnt=0;ti=time.monotonic()
 kv={}
 for n in ['narva_trial.pbo','baltic_stream_pilot.pbo']:
  f,x,t,pr=tabla(n)
  u=pr['prefix'].replace(chr(92),'/').lower()+'/'
  with f.open('rb') as k:
   if n.startswith('baltic_'):assert sha(f)==A['archivos'][n]
   for nombre,obj in t.items():
    if nombre.endswith('.p3d')and (nombre.startswith('streams/')or n.startswith('baltic_')):
     k.seek(obj.offset);kv[u+nombre]=k.read(obj.size)
 print('recursos',len(kv),time.monotonic()-ti,flush=True)
 piezas={};ts=defaultdict(list);counts=Counter();prev=-1
 for z,k in enumerate(ix[order]):
  mod=int(ob['model'][k]);n=ns[mod];ident=int(ob['ids'][k])
  if mod!=prev:
   raw=kv.get(n);raw=raw if raw is not None else recurso(n)
   modelo=od.ODOL.from_bytes(raw,strict=True)
   assert not modelo.lod_errors,(mod,n)
   prev=mod
  mat=ob['matrix'][k].reshape(4,3).astype(float)
  g=materializar(modelo,mat,n)
  if not g:
   counts['sin_roadway']+=1
   vis=modelo.lods[0]
   ixv=[u for se in vis.sections if se.texture_index>=0 and any(v in vis.textures[se.texture_index].lower()for v in ('flowmap','normalmap1')) for u in se.get_face_indices(vis.faces)]
   if len(ixv):
    ta=np.array([(f.vertex_indices[0],x,y)for idx in ixv for f in [vis.faces[idx]] for x,y in pairwise(f.vertex_indices[1:])],dtype=int)
    verts=np.array([xyz(q)for q in vis.vertices])
    g['vista']=verts[ta]@mat[:3]+mat[3]
  for key in ('vista','agua','grava','gravaV'):
   arr=g.get(key)
   if arr is not None and len(arr)>0:
    if key=='gravaV' and len(arr)>4000:counts['gravaV_prolija']+=1
    counts[key]+=len(arr)
    ts[key].append(arr.astype('f'))
    ts[key+'id'].append(np.full(len(arr),ident,dtype='i'))
  if z%1200==0:print(z,round(time.monotonic()-ti,1),counts,flush=True)
 print('leidos',len(ix),len(np.unique(ob['model'][ix])),counts,flush=True)
 for t in ('vista','agua','grava','gravaV'):
  a=ts.pop(t);i=ts.pop(t+'id')
  np.savez_compressed(C/('rio_'+t+'.npz'),t=np.vstack(a),i=np.hstack(i));del a,i
 print(limite(),flush=True)
 save(E/'corrientes.json',dict(tabla=code(ob[ix].tobytes()),objetos=len(ix),modelos=len(np.unique(ob['model'][ix])),caras=counts,lector=sha(J/'fuentes/vanilla.py')))
if __name__=='__main__':leer()
