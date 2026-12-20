from ribazos import *
from road_texture_inputs.consume import read_paa,dds
from itertools import product
sources=['puentes2','pli1','curso2','inc1','orilla1','centro1','curso3']
def grupo():
 groups={}
 for d in sources:
  for i,s in read(D/d/'resultado.json').items():
   assert int(i)not in groups or int(i)==zt or (d=="curso3"and groups[int(i)]["serie"]=="curso2")
   groups[int(i)]={**s,'serie':d}
 return groups
def arch(r,source=False):
 return D/r['serie']/('project/tramos' if source else 'native/output')/Path(r['name']).name
def objnew(i,r):
 b=arch(r).read_bytes();assert code(b)==r['compiled']
 p=pose(i)
 if r.get('world_space'):p=np.vstack((np.eye(3),p[3]))
 return materialize(load(i,b),p,r['name'])
def fields(cat):
 allw=[];allg=[];allc=[];allb=[]
 args=[('vista',allw),('gravaV',allg),('agua',allc),('grava',allb)]
 refs=set(int(s) for s in db['vistaid'])|set(int(s) for s in db['gravaid'])
 for i in refs-set(cat):
  for k,vals in args:
   t=only(k,i)
   if len(t):vals.append(t)
 for i in list(cat)+list(range(16826259,16826265))+[16819846,16819847]:
  if i not in cat and i in refs:continue
  if i in cat:
   r=cat[i]
   if ('firme'in r or 'pilares'in r)and i!=19400239:continue
   ob=objnew(i,r)
  else:ob=original(i)
  for k,vals in args:
   if k in ob and len(ob[k]):vals.append(ob[k])
 return [np.vstack(v)for _,v in args]
def probes(sites):
 # Centros de las celdas a 1 m del material de terreno, con solape de teselas.
 a=set()
 for x,z in sites:
  a.update(product(range(int(x)-28,int(x)+29),range(int(z)-28,int(z)+29)))
 for n in cursos:
  for x,z in curve(n)[::64]:a.update(product(range(int(x)-7,int(x)+8),range(int(z)-7,int(z)+8)))
 return np.array(sorted(a))+.5
def control(t,root):
 vv,gg,ww,cc=t
 log={}
 for n in cursos:
  ax=curve(n);xx=ax
  g=suelo1(xx);s={}
  if n=='Zhelcha':
   z=np.arange(1147.63,1159.5,.05);xc=1427.97+.54*fade((z-1152)/5.7)
   xx=np.vstack([np.column_stack((xc+dx,z))for dx in np.arange(-.62,.625,.05)])
   g=suelo1(xx)
  for k,w,h in [('visible',vv,gg),('contacto',ww,cc)]:
   r=lamina(w,xx)-np.maximum(lamina(h,xx),g)
   s[k]=dict(muestras=len(r),seco=int((r<=0).sum()),minimo=float(r.min()))
   if np.any(r<=0):print('Revisar',n,k,len(r[r<=0]),xx[r<=0][::20][:4].round(2))
   if n=='Zhelcha':assert r.min()>.10
  log[n]=s
 save(root/'pases.json',log)
def tile(src,mask):
 assert src[:2]==b'\x05\xff'and src[38:42]==b'SFFO'and len(src)>112
 dst=bytearray(src[:112]);end=112;counts=[]
 for level in range(8):
  s=512>>level;start=end
  assert start==struct.unpack_from('<I',src,46+level*4)[0]
  w,h=struct.unpack_from('<HH',src,start);assert w&32767==h==s
  size=int.from_bytes(src[start+4:start+7],'little');end=start+7+size
  qa=src[start:end];keep=qa
  n=0
  if level<3:
   r=1<<level
   ix=mask.reshape(s,r,s,r).mean((1,3))>=.75
   blocks=ix.reshape(s//4,4,s//4,4).transpose((0,2,1,3)).reshape(-1,16)
   q0=lzokay.decompress(qa[7:],h*h)if w&32768 else qa[7:]
   img=bytearray(q0)
   for j0 in np.flatnonzero(blocks.any(1)):
    j=int(j0)
    offset=j*16+8
    a,b,u=struct.unpack_from('<HHI',q0,offset)
    sel=blocks[j]
    if a==b==0:continue
    values=[(u>>(k*2))&3 for k in range(16)]
    if not b or not a:mid=0 if not a else 1
    else:
     rest=set(v for k,v in enumerate(values) if not sel[k])
     if a!=b and len(rest)>1:continue
     default=next(iter(rest),0)
     if default>1 and a!=b:continue
     a,b,mid=b if default==1 else a,0,1
     values=[0]*16
    for v in np.flatnonzero(sel):values[v]=mid
    code0=sum(v<<(k*2)for k,v in enumerate(values))
    struct.pack_into('<HHI',img,offset,a,b,code0)
   if img!=q0:
    orig=np.asarray(dds(q0,h,h,0xff05))
    new=np.asarray(dds(bytes(img),h,h,0xff05))
    delta=np.any(orig!=new,axis=2)
    assert not (delta&~ix).any()and not new[delta,:3].any()and np.array_equal(new[:,:,3],orig[:,:,3])
    n=int(delta.sum())
    if n:
     block=lzokay.compress(bytes(img))if w&32768 else bytes(img)
     keep=qa[:4]+len(block).to_bytes(3,'little')+block
  off=len(dst)
  struct.pack_into('<I',dst,46+level*4,off);dst.extend(keep);counts.append(n)
 assert len(src)-end in (4,5,6)
 dst.extend(src[end:])
 if not sum(counts):return src,counts
 act,chain=read_paa(bytes(dst),0xff05);assert len(chain)==8
 first,_=read_paa(src,0xff05)
 delta=np.any(np.array(act)!=np.array(first),axis=2)
 assert delta.sum()==counts[0] and not (delta&~mask).any()
 return bytes(dst),counts
def pintar(root):
 rasante();a=grupo();t=fields(a);vv,gg,ww,cc=t
 control(t,root)
 centers=np.array(list(foto.values())[:40])
 p=probes(centers)
 w=lamina(vv,p);g=suelo1(p)
 g=np.maximum(g,lamina(gg,p))
 wet=w>g+.005
 print('Muesta',len(p),'inundado',wet.sum())
 sel=p[wet]
 dest=root/'layers';dest.mkdir(exist_ok=True)
 files={};wettiles=set()
 x=sel[:,0].astype(int);r=12287-sel[:,1].astype(int)
 for u,v in set(zip(x//384,r//384)):
  wettiles.update((i,j)for i,j in product(range(u-1,u+2),range(v-1,v+2))if 0<=i<32 and 0<=j<32)
 for i,j in sorted(wettiles):
  cols=x-(384*i-64);rows=r-(384*j-64)
  m=(cols>=0)&(cols<512)&(rows>=0)&(rows<512)
  if not m.any():continue
  name=f'm_{i:03}_{j:03}_lca.paa'
  key=world+'/data/layers/'+name;src=data(key)
  mask=np.zeros((512,512),dtype=bool)
  mask[rows[m],cols[m]]=True
  new,changes=tile(src,mask)
  if src==new:continue
  (dest/name).write_bytes(new);files[key]=dict(antes=code(src),despues=code(new),pixeles=changes)
 print('Capas',len(files),'suma',np.sum([r['pixeles'] for r in files.values()],0))
 save(root/'mascaras.json',files)
if __name__=='__main__':
 root=D/sys.argv[1]
 root.mkdir(exist_ok=True)
 pintar(root)
