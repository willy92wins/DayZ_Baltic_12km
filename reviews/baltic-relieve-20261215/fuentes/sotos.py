from aluvial import *
from paquerel import pbo
import paquerel,biomas
import re
def catalogo(extras=()):
 q=grupo()
 for i in conservar_original:q.pop(i)
 for d in ['boca2','orilla2','vega1',*extras]:
  for key,row in read(D/d/'resultado.json').items():
   assert (q[int(key)]['name'] if int(key) in q else model(int(key)))==row['name']
   q[int(key)]={**row,'serie':d}
 return q
def hierba(src,bands):
 dst=bytearray(src[:112]);end=112;counts=[]
 for level in range(8):
  s=512>>level;start=end
  assert start==struct.unpack_from('<I',src,46+level*4)[0]
  w,h=struct.unpack_from('<HH',src,start);assert w&32767==h==s
  size=int.from_bytes(src[start+4:start+7],'little');end=start+7+size
  qa=src[start:end];keep=qa;n=0
  if level<3:
   r=1<<level
   ix=bands.reshape(s,r,s,r).mean((1,3))
   ix[ix<(.1 if not level else .47)]=0
   blocks=ix.reshape(s//4,4,s//4,4).transpose((0,2,1,3)).reshape(-1,16)
   q0=lzokay.decompress(qa[7:],h*h)if w&32768 else qa[7:]
   img=bytearray(q0)
   for j0 in np.flatnonzero(blocks.any(1)):
    j=int(j0)
    offset=j*16+8
    a,b,u=struct.unpack_from('<HHI',q0,offset)
    sel=blocks[j]
    values=[(u>>(k*2))&3 for k in range(16)]
    # Solo intervenir en grava negra. Se conservan las demás familias de superficies.
    if not a and not b:
     a=2016;values=[1]*16
    elif a and not b and set(values)=={1}:a=2016
    elif not a and b and set(values)=={0}:b=2016
    if a==0 and b>=1408 and b&~2016==0:
     for v in np.flatnonzero(sel):
      if values[v]==0:values[v]=1 if sel[v]>.88 else 3 if sel[v]>.45 else 2
    elif b==0 and a>=1408 and a&~2016==0:
     for v in np.flatnonzero(sel):
      if values[v]==1:values[v]=0 if sel[v]>.88 else 2 if sel[v]>.45 else 3
    else:continue
    code0=sum(v<<(k*2)for k,v in enumerate(values))
    struct.pack_into('<HHI',img,offset,a,b,code0)
   if img!=q0:
    orig=np.asarray(dds(q0,h,h,0xff05))
    new=np.asarray(dds(bytes(img),h,h,0xff05))
    delta=np.any(orig!=new,axis=2)
    assert not (delta&(ix<=0)).any()and not orig[delta,:3].any()and not new[delta,0].any()and not new[delta,2].any()and np.array_equal(new[:,:,3],orig[:,:,3])
    n=int(delta.sum())
    if n:
     block=lzokay.compress(bytes(img))if w&32768 else bytes(img)
     keep=qa[:4]+len(block).to_bytes(3,'little')+block
  off=len(dst)
  struct.pack_into('<I',dst,46+level*4,off);dst.extend(keep);counts.append(n)
 dst.extend(src[end:])
 if not sum(counts):return src,counts
 act,chain=read_paa(bytes(dst),0xff05);assert len(chain)==8
 first,_=read_paa(src,0xff05)
 delta=np.any(np.array(act)!=np.array(first),axis=2)
 assert delta.sum()==counts[0] and not (delta&(bands==0)).any()
 return bytes(dst),counts
def vegetacion(root,cat,locales,realizar=rasante):
 realizar()
 v=fields(cat);control(v,root)
 vv,gg,ww,cc=v
 # Material bajo el cauce y transición a hierba corta en laderas desnudas.
 p=probes(np.array(list(foto.values())[:40]));x,z=p.T
 wet=lamina(vv,p);g=suelo1(p);vs=lamina(gg,p);surf=np.maximum(g,vs)
 water=wet>surf+.005
 partner=cKDTree(p[water]);distance,k=partner.query(p)
 dist=cKDTree([foto[n]for n in locales]).query(p)[0]
 dz=g-wet[water][k]
 base=(g>wet+.012)&(surf-g<.14)&(dz>.031)&(dz<3.36)&(distance<11.2)&(dist<23)&(distance>1.18)
 m=(2047-np.rint(z/6).astype(int),np.rint(x/6).astype(int))
 base&=(~(M['firme'][m]|M['tren'][m]|M['apoyos'][m]))|((np.hypot(x-11356,z-6720)<12)&(g<5.4))|((np.hypot(x-8431,z-7559)<16)&(g<4.2))
 assert not (base & water).any()
 var=.445+.24*np.sin(.613*x-.198*z)+.27*np.cos(.49*z+x*.183)+.19*np.sin(x*.98+z*.837)
 weight=np.where(base,np.clip(.42+var,0,1)*fade((distance-.89)/2.85)*fade((11.-distance)/3.7)*fade((22.8-dist)/5.7),0)
 assert not np.max(weight[water])
 dest=root/'layers';dest.mkdir(exist_ok=True)
 files={};wettiles=set();x=x.astype(int);r=12287-z.astype(int)
 active=water|(weight>.1)
 for u,v in set(zip(x[active]//384,r[active]//384)):
  wettiles.update((i,j)for i,j in product(range(u-1,u+2),range(v-1,v+2))if 0<=i<32 and 0<=j<32)
 for i,j in sorted(wettiles):
  cols=x-(384*i-64);rows=r-(384*j-64)
  m=(cols>=0)&(cols<512)&(rows>=0)&(rows<512)&active
  if not m.any():continue
  name=f'm_{i:03}_{j:03}_lca.paa'
  key=world+'/data/layers/'+name;src=data(key)
  hdr=next(k for k in tables(2) if k.endswith('rvmat')and f'p_{i:03}-{j:03}' in k)
  masks=re.findall(rb'cp_[a-z0-9_]+_ca[.]paa',data(world+'/'+hdr))
  assert masks[:3]==[b'cp_gravel_ca.paa',b'cp_conifer_common1_ca.paa',b'cp_grass_ca.paa'],(hdr,masks)
  mask=np.zeros((512,512),dtype=bool)
  mask[rows[m],cols[m]]=water[m]
  new,changes=tile(src,mask)
  dry=np.zeros(mask.shape);dry[rows[m],cols[m]]=weight[m]
  new,actual=hierba(new,dry)
  if src==new:continue
  (dest/name).write_bytes(new);files[key]=dict(antes=code(src),despues=code(new),pixeles=changes,herbazal=actual)
 print('Capas',len(files),'lechos',np.sum([r['pixeles'] for r in files.values()],0)[:3],'laderas',np.sum([r['herbazal'] for r in files.values()],0)[:3])
 save(root/'mascaras.json',files)
def paso(box,extras):
 r=D/box;r.mkdir(exist_ok=True)
 cat=catalogo(extras)
 for n in ('baltic_trial.wrp','terreno.json'):
  f=r/n;q=D/'roll1'/n
  if not f.exists():os.link(q,f)
  assert f.samefile(q)
 print('Modif.',len(cat),Counter(x['serie']for x in cat.values()))
 sitios=['SABA','T101','T102','T104','T105','T106','T106B','LY1','LY2','LY3','TOS1','TOS2','ZGIRO','ZLADO','ZCURVA','GIRO25','LECHO25','KUREYA','OR113','LEMO','LEMO2','SABAE','ORE1','ORE4','SISTA']
 vegetacion(r,cat,sitios)
 old=read(r/'terreno.json')
 assert sorted([[int(x),int(z),*row]for (x,z),row in patches.items()])==sorted(old['alturas'])
 save(r/'grupo.json',cat)
def pack(box):
 r=D/box
 paquerel.grupo=lambda:{int(k):v for k,v in read(r/'grupo.json').items()}
 paquerel.run(box)
if __name__=='__main__':
 box=sys.argv[1]
 if sys.argv[2]=='pack':pack(box)
 else:paso(box,sys.argv[3:])
