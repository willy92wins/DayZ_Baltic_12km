from corregir import *
import _winapi
lip=sh.box(5679,5367,5682,5376).union(sh.box(5682,5367,5685,5370))
def recortar(t):
 out=[]
 for tri in t:
  poly=sh.Polygon(tri[:,::2])
  if poly.intersection(lip).area<1e-10:
   out.append(tri);continue
  assert abs(tri[:,1]-1.95).max()<.000003
  for f in sh.get_parts(sh.constrained_delaunay_triangles(poly.difference(lip))):
   if f.area<1e-6:continue
   ps=sh.get_coordinates(f)[:3]
   out.append(np.column_stack([ps[:,0],np.full(3,tri[0,1]),ps[:,1]]))
 a=orient(np.array(out));assert abs(area(t).area-area(a).area-36)<.00003
 return a
def layers(root):
 directory=root/'project'/'baltic_water_v30';directory.mkdir(parents=True,exist_ok=True)
 rows=[]
 chain=[16819886,16819887,16819910,16819907,16819922]
 sa=edit('SA')
 for k,s in [(16819810,'LE'),(16819811,'LE'),(16819577,'VR')]+[(a,'SA')for a in chain]:
  c,v,b,new,q=edit(s) if s!='SA' else sa
  name,M=centers(k)
  assert np.array_equal(M[:3],np.eye(3))and np.count_nonzero(fijos['model']==names.index(name))==1 and k not in targets
  orig=[]
  for db in dbs:
   tri,idx,_=db.db['laminas']
   orig.append(tri[idx==k].copy())
  old,vis=orig;assert len(old) and len(vis)
  if s=='LE':
   if k==16819811:old,vis=recortar(old),recortar(vis)
   def portion(t):
    assert not ((t[:,:,0].min(axis=1)<5661)&(t[:,:,0].max(axis=1)>5661)).any()
    return t[(t[:,:,0].mean(axis=1)<5661)==(k==16819810)]
   new,q=portion(new),portion(q)
  if s=='SA':
   def boundsome(t):
    keys=np.searchsorted([5988,6042,6072,6105],t[:,:,0].mean(axis=1))
    take=(keys==chain.index(k))&(t[:,:,0].max(axis=1)>5922)
    return t[take]
   new,q=boundsome(new),boundsome(q)
  assert area(vis).intersection(area(q)).area<.001
  phy=orient(np.concatenate([old,new]))-M[3]
  display=orient(np.concatenate([vis,q]))-M[3]
  assert area(old).intersection(area(new)).area<.001
  bounds=area(phy).bounds
  model=p31.build_model(phy.tolist(),bounds,display.tolist())
  positions={}
  for tri in phy:
   for x,y,z in tri:
    key=round(x,6),round(z,6)
    assert abs(positions.setdefault(key,y)-y)<.00001,(k,key,positions[key],y)
  for pt in model.lods[-1].points:
   x,_,z=pt.coords;pt.coords=(x,round(positions[(x,z)],6),z)
  extent=np.maximum(np.max(np.abs(np.vstack([phy,display]).reshape(-1,3)),axis=0),[.05,.001,.05])
  for lod in (model.lods[0],model.lods[2]):
   if lod.resolution==1.e15:lod.points.clear()
   for signs in [(-1,-1,-1),(-1,1,1),(1,1,-1),(1,-1,1)]:
    pt=py.Point();pt.coords=tuple(extent*signs);lod.points.append(pt)
  buf=io.BytesIO();model.write(buf)
  dest=root/'project'/name;dest.write_bytes(buf.getvalue())
  np.savez(root/(str(k)+'.npz'),contacto=phy+M[3],vista=display+M[3])
  rows.append(dict(oid=k,name=name,source=sha(dest),pose=M,antes=len(old),ahora=len(phy),caras_vista=len(display)))
  print(k,len(old),len(phy))
 return rows
def build(root,rows):
 P=root/'project';out=root/'native'
 for k in ['bin','Core','DZ']:
  target=(V/'proyecto04'/k).resolve(strict=True)
  if not (P/k).exists():_winapi.CreateJunction(str(target),str(P/k))
  assert target.samefile(P/k)
 (out/'output').mkdir(parents=True)
 resources=out/'resources/water';resources.mkdir(parents=True)
 cmd=cc.directory_command(P,out,P/rows[0]['name'])
 cmd[6]='-textures='+str(resources);cmd[-1]='*.p3d'
 assert sha(cmd[0])==read(B/'inputs.json')['compiler']
 save(root/'author.json',dict(entradas=rows,cmd=cmd))
 with (out/'native.log').open('wb') as log:
  result=sp.run(cc.raw_command(cmd),executable=cmd[0],cwd=P,stdin=sp.DEVNULL,stdout=log,stderr=sp.STDOUT,creationflags=sp.CREATE_NO_WINDOW)
 assert not result.returncode
 for row in rows:
  p=out/'output'/Path(row['name']).name
  t1,t2=fromfile(p,np.array(row['pose']))
  expected=np.load(root/(str(row['oid'])+'.npz'))
  errors=[]
  for key,actual in [('contacto',t1),('vista',t2)]:
   assert len(actual)==row['ahora' if key=='contacto' else 'caras_vista'],(row['oid'],len(actual),row['ahora'])
   def rowset(q):
    u=np.array([sorted(r,key=lambda t:(round(t[0],4),round(t[2],4),round(t[1],5)))for r in q])
    return u.reshape(len(q),9)
   src=rowset(expected[key]);outrows=rowset(actual)
   dev,hit=cKDTree(outrows).query(src)
   assert dev.max()<.0001 and len(set(hit))==len(src),(row['oid'],key,dev.max(),len(set(hit)))
   errors.append(float(dev.max()))
  row.update(compiled=sha(p),error=errors)
 save(root/'agua.json',rows)

if __name__=='__main__':
 root=P/sys.argv[1]
 rows=layers(root)
 save(root/'declarado.json',rows);build(root,rows)
 print('piezas verificadas',len(rows))
