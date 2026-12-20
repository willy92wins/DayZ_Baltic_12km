from balance import *
import _winapi
def finish():
 g=np.load(U/'g5.npy')
 # Ease the straight west shoulder without making a new beak next to the shallow roots.
 for x,z,val in [(2040,5274,2.65),(2034,5280,2.87),(2052,5286,2.78),(2046,5304,2.68)]:
  g[where(x,z)]=min(g0[where(x,z)],val)
 assert not ((g!=g0)&(g0<=1.025)).any()
 print('ajuste',int(np.count_nonzero(g!=g0)),float(np.max(g0-g)))
 assert not ((pisos(g)>6*np.tan(np.deg2rad(35)))&(pisos(g0)<=6*np.tan(np.deg2rad(35)))).any()
 assert np.max(g-g0)<=0
 for n in ('firme','tren','apoyos','reserva','humedal','ambiental','navegable'):assert not (fixed[n]&(g!=g0)).any()
 return g
def getheights(tri,pose):
 return tri@pose[:3]+pose[3]
def centers(k):
 ob=fijos[fijos['ids']==k][0]
 return names[ob['model']],ob['matrix'].reshape(4,3)
def sortedt(t):
 return np.array(sorted(tuple(sorted(tuple(x)for x in q))for q in t))
def fromfile(p,M):
 ob=od.ODOL.from_bytes(p.read_bytes(),strict=True);assert not ob.lod_errors and ob.version==56
 return trid(ob.lods[-1],M,True),trid(ob.lods[0],M)
shelves={16821214,16821215,16821255,16821256,19399362,16817946,19399363}
def layers(G,root):
 plan,a,b=recover();directory=root/'project'/'baltic_water_v30';directory.mkdir(parents=True)
 rows=[]
 for k,chunks in plan.patches.items():
  if k in shelves:
   chunks=[s for s in chunks if np.min(G[where(s[:,:,0],s[:,:,2])])<=s[0,0,1]+.093]
   if not chunks:continue
  name,M=centers(k)
  assert np.array_equal(M[:3],np.eye(3))and np.count_nonzero(fijos['model']==names.index(name))==1 and k not in targets
  orig=[]
  for key in ('contacto','vista'):
   t=np.load(U/(key+'.npy'),mmap_mode='r')
   idx=np.load(U/(key+'Id.npy'))
   orig.append(t[idx==k].copy())
  old,vis=orig
  new=orient(np.concatenate(chunks))
  # Terrain-facing, pond and visible faces retain the separate native heights on the shared borders.
  q=new.copy()
  if k==16821867:
   t,i,_=b.db['laminas']
   loc=t[np.isin(i,[16821866,16821867,16821868,16821869])]
   arr=q.reshape(-1,3)
   levels=lamina(loc,arr[:,::2])
   arr[:,1]=np.where(levels>0,levels,arr[:,1])
  if k==16819847:
   t,i,_=b.db['laminas']
   arr=q.reshape(-1,3)
   levels=lamina(t[i==16826260],arr[:,::2])
   choose=(levels>0)&(arr[:,2]>1222.)
   arr[choose,1]=levels[choose]
  if k==16824012:
   # Blend the shoulders against the existing narrow channel. The top of the original
   # visual apron drops below the bed just before the wider downstream water takes over.
   arr=q.reshape(-1,3)
   line=(arr[:,2]>6647.48)&(arr[:,2]<6653.8)&(abs(arr[:,0]-11310)<.409)
   arr[line,1]=1.47499552
   patch=np.array([[x,1.44999552,z]for x,z in [(11309.5927,6653.4),(11310.4073,6653.4),(11310.4073,6655.09),(11309.5927,6655.09)]])
   q=orient(np.concatenate([q,patch[[[0,1,2],[0,2,3]]]]))
  phy=orient(np.concatenate([old,new]))-M[3]
  display=orient(np.concatenate([vis,q]))-M[3]
  assert len(old)==len(vis) and area(old).intersection(area(new)).area<.001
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
 g=finish();root=U/sys.argv[1]
 rows=layers(g,root);np.save(root/'alturas.npy',g)
 save(root/'declarado.json',rows);build(root,rows)
 print('piezas verificadas',len(rows))
