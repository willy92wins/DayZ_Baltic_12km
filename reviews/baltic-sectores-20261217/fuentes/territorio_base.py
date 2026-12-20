from flora import *
from road_texture_inputs.consume import dds
sys.path.insert(0,str(D/'micros'));import lzokay
atlas=read(V/'atlas.json')
def capa(i,j,c='m'):return world+f'/data/layers/{c}_{i:03}_{j:03}_'+('lca.paa'if c=='m'else 'lco.paa')
def principal(src):
 kind=int.from_bytes(src[:2],'little')
 ofs=struct.unpack_from('<I',src,src.index(b'GGATSFFO')+12)[0]
 wh=struct.unpack_from('<HH',src,ofs)
 size=int.from_bytes(src[ofs+4:ofs+7],'little');data=src[ofs+7:ofs+7+size]
 assert wh in [(512,512),(32768+512,512)]
 if wh[0]>512:data=lzokay.decompress(data,(512**2 if kind==0xff05 else 512**2//2))
 return np.array(dds(data,512,512,kind))[:,:,:3]
def texturas():
 paletas=Counter();parche=defaultdict(list)
 path,hd,t,attrs=tabla()
 # 6 m, centro del nodo más cercano. La comparación de recortes se hace sobre las copias del mismo texel.
 salida={c:np.zeros((2048,2048,3),np.uint8)for c in ['m','s']}
 discrepancias=[]
 with path.open('rb') as f:
  for c in salida:
   for j in range(32):
    ult=None
    for i in range(32):
     n=capa(i,j,c);a=t[n[len(world)+1:]]
     f.seek(a.offset);b=f.read(a.size)
     rgb=principal(b)
     if ult is not None:
      n_error=np.count_nonzero((rgb[:,:128]!=ult).any(2))
      if n_error:discrepancias.append((i,j,c,n_error))
     ult=rgb[:,-128:].copy()
     salida[c][64*j:64*(j+1),64*i:64*(i+1)]=rgb[69:448:6,64:448:6]
   np.save(C/(c+'6.npy'),salida[c])
  for n in rnames[1:]:
   a=t[n[len(world)+1:]];f.seek(a.offset)
   names=re.findall(r'cp_([a-z0-9_]+)_ca.paa',f.read(a.size).decode('latin1'))
   paletas[tuple(names)]+=1
 print('paletas',paletas.most_common(5),'juntas',len(discrepancias),discrepancias[:3],flush=True)
 save(E/'capas_inicial.json',dict(paletas=[[k,v]for k,v in paletas.items()],juntas=discrepancias))
def grid(x,z):
 return np.rint(6141-z*.5).astype(int).clip(0,6143),np.rint(x*.5).astype(int).clip(0,6143)
def convertir(p):return np.rint((np.asarray(p)*[1,-1]+[0,N])/2.).astype('i').ravel().tolist()
def linea(paso=1.5):
 campos={}
 for k in ('vial','tren','agua'):
  im=Image.new('L',(6144,6144),0);d=ImageDraw.Draw(im)
  if k=='vial':
   for ps in atlas['existing']+atlas['junctions']:d.polygon(convertir(ps),1)
   for e in atlas['roads']:d.line(convertir(e['p']),1,width=[6,5,4][e['cat']])
   for tri in np.load(V/'rueda04.npy'):d.polygon(convertir(tri[:,::2]),1)
  elif k=='tren':
   for ps in atlas['tracks']:d.line(convertir(ps),1,width=5)
   for s in atlas['stops']:
    u,v=convertir(s['p']);d.ellipse([u-12,v-12,u+12,v+12],1)
  else:
   for tri in np.load(V/'wet.npy'):d.polygon(convertir(tri[:,::2]),1)
  g=np.asarray(im).astype(bool)
  if k=='agua':
   g|=np.load(F/'water.npy',mmap_mode='r')>-.55
   for i in range(0,6144,256):
    g[i:i+256]|=altura(np.arange(6144)[None,:]*2,N-2*np.arange(i,i+256)[:,None])<.98
  campos[k]=g;print(k,np.sum(g),flush=True)
 np.savez_compressed(C/'zonas2.npz',**campos)
def mapas():
 assert sha(J/'fuentes/limites.npz')=='192498488cec9139be0e3e316005ea4d76775768e9f9599038c1eed3de61c795'
 with np.load(C/'zonas2.npz')as r:
  mask={k:np.asarray(u) for k,u in r.items()}
 with np.load(J/'fuentes/limites.npz')as r:
  lim={k:np.asarray(u) for k,u in r.items()}
 mask3={k:m.reshape(2048,3,2048,3).any((1,3)) for k,m in mask.items()}
 for key,m0 in mask3.items():lim['d'+key]=(ndi.distance_transform_edt(~m0)*6).astype('f')
 lim['agua']=mask3['agua']
 a,b=np.gradient(h,6);lim['desnivel']=np.hypot(a,b)
 cont={}
 for r in ['tronco','conifera','frondosa','matorral','carrizo']:
  y=np.zeros_like(h);np.add.at(y,celda(*xz[tipos==r].T),1)
  cont[r]=y
 lim.update(cont)
 np.savez_compressed(C/'situacion.npz',**lim)
 print('áreas',[(k,round(float(a.mean())*151,2))for k,a in mask3.items()],flush=True)
if __name__=='__main__':texturas();linea();mapas()
