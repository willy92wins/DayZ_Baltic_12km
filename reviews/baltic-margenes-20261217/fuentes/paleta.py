from base import *
def extraer(src):
 # GGATSFFO. Las capas de suelo son DXT5 y la máscara común de ribera es DXT1.
 kind=struct.unpack_from('<H',src)[0];bs={0xff01:8,0xff05:16}[kind]
 offset=src.index(b'GGATSFFO')+12
 offs=struct.unpack_from('<16I',src,offset);mips=[];fin=offs[0]
 for x in offs:
  if x==0:break
  assert x==fin,(x,fin)
  w,h=struct.unpack_from('<HH',src,x);packed=w>32767;w&=32767
  assert w==h and w>=4 and not(w&(w-1))and (not mips or mips[-1][0]==2*w)
  n=int.from_bytes(src[x+4:x+7],'little');fin=x+7+n
  b=src[x+7:fin];lb=w*h*bs//16
  if packed:b=lzokay.decompress(b,lb)
  assert len(b)==lb
  mips.append((w,packed,src[x:fin],b))
 assert mips[-1][0]==4 and src[fin:]==b'\0'*6
 return kind,offset,src[:offs[0]],mips
def reunir(src,datos):
 kind,offset,head,mips=extraer(src);out=bytearray(head)
 for j,(w,packed,o,b) in enumerate(mips):
  struct.pack_into('<I',out,offset+4*j,len(out))
  t=datos.get(j,b)
  if b==t:out.extend(o);continue
  assert len(t)==len(b)
  r=lzokay.compress(t)if packed else t
  out.extend(o[:4]);out.extend(len(r).to_bytes(3,'little'));out.extend(r)
 out.extend(b'\0'*6);a=bytes(out)
 check=extraer(a)[3]
 assert len(check)==len(mips)and all(v[3]==datos.get(j,mips[j][3])for j,v in enumerate(check))
 return a
def rgb565(colors):
 v=np.clip(np.rint(np.clip(colors,0,255)*np.array([31.,63.,31.])/255),0,63).astype('i')
 return (v[...,0]<<11)+(v[...,1]<<5)+v[...,2]
def inv565(q):
 t=np.stack([q>>11,(q>>5)&63,q&31],axis=-1);u=np.array([3,2,3])
 return (t<<u)|(t>>(8-2*u))
def extremos(c1,c2):
 a,b=inv565(c1),inv565(c2)
 return np.stack((a,b,(2*a+b)//3,(a+2*b)//3),axis=1)
def autover():
 rng=np.random.default_rng(945)
 p=rng.integers(1<<15,1<<16,1024);q=rng.integers(0,1<<15,1024)
 pal=extremos(p,q)
 for k in (0xff01,0xff05):
  buf=b''.join((b'\xff'*8 if k==0xff05 else b'')+struct.pack('<HHI',a,b,0xe4e4e4e4)for a,b in zip(p,q))
  xx=np.asarray(dds(buf,4,4096,k))[::4,:,:3].astype(int)
  assert np.array_equal(xx,pal),abs(xx-pal).max()
def mult(b,old,targets,active):
 p,q=struct.unpack_from('<HH',b,8)
 O=old.reshape(16,3).astype(int);T=targets.reshape(16,3);v=active.ravel()
 if not np.any(v)or np.max(abs(T-O))<4:return b
 mix=T[v]
 # Abanico de candidatos. Los extremos de origen siempre están presentes.
 base=[mix,O,mix.mean(0)[None,:],np.array([[0,0,0],[0,255,0],[255,0,0],[112,140,0],[65,187,0],[173,79,0]])]
 if v.sum()>1:
  u=mix-mix.mean(axis=0);u0=np.linalg.eigh(u.T@u)[1][:,-1]
  pos=u@u0;cs=mix.mean(0)+np.array([np.min(pos),np.max(pos)])[:,None]*u0
  base.append(cs)
  for k in (0.25,0.5,1.):
   base.append(cs+(cs-cs[::-1])*k)
 if (~v).any():
  sv=np.unique(O[~v],axis=0)
  cm=mix.mean(0)
  for k in (.5,1.,2.,3.):base.append(sv+(cm-sv)*k)
 cand=np.unique(np.r_[rgb565(np.vstack(base)),p,q])
 r,c=np.tril_indices(len(cand),-1)
 a=np.r_[p,cand[r]];g=np.r_[q,cand[c]]
 pal=extremos(a,g)
 if (~v).any():
  good=np.ones(len(a),bool)
  for col in np.unique(O[~v],axis=0):
   good&=(pal==col).all(2).any(1)
  a=a[good];g=g[good];pal=pal[good]
 assert len(a)
 # Penalizar el error de la fracción de grava aunque la paleta mezcle hierba y bosque.
 err=pal[:,None,:,:]-T[None,:,None,:]
 cost=.57*(err**2).sum(3)+1.4*err.sum(3)**2
 cost+=np.maximum(0,pal.sum(2)[:,None,:]-np.maximum(255,O.sum(1))[None,:,None])**2*9.
 idx=np.argmin(cost,axis=2)
 v0=np.min(cost,axis=2).sum(1)
 initial=.57*((O-T)**2).sum()+1.4*((O-T).sum(1)**2).sum()
 j=int(v0.argmin())
 if v0[j]>=initial-20.:return b
 pts=idx[j]
 assert np.all(pal[j,pts][~v]==O[~v])
 return b[:8]+struct.pack('<HHI',a[j],g[j],sum(int(t)<<(2*m)for m,t in enumerate(pts)))
if __name__=='__main__':
 autover()
 for src in (data(mask),data(world+'/data/layers/m_015_020_lca.paa')):
  print(hex(extraer(src)[0]),[(w,len(s))for w,c,s,b in extraer(src)[3]],src==reunir(src,{}))
