from angelC import *
def reg(p):
 inv=code(b''.join(n.encode('ascii')+b'\0'for n in sorted(names)))
 assert vv.LARGE_MODEL_INVENTORIES.setdefault(len(names),inv)==inv
 h=p.open('rb').read(32<<20)
 return vv.world_sections(h,p.stat().st_size)[0]
def tiles(p):
 a=reg(p);order=vv.tile_order()
 off=np.r_[a['object_tiles'].ravel()[order],a['count']*64].astype('i8')
 maps=np.r_[a['map_tiles'].ravel()[order],a['map_size']].astype('i8')
 assert np.all(np.diff(off)>=0)and np.all(off%64==0)
 b=a['offset']+a['count']*64
 with p.open('rb') as f:f.seek(b);tail=f.read()
 return a,order,off,maps,b,tail
def root(i):
 g=pose(i)
 return g[3]-xyz(odol(i).model_info.bounding_center)@g[:3]
def inspect():
 a,order,off,maps,b,tail=tiles(D/'M/baltic_trial.wrp')
 for i in [17012263,17007897,17011124,17008414,17010119,17012076,17362025,17361086,17362401]:
  rd=np.flatnonzero(tab['ids']==i).item()
  j=np.searchsorted(off,64*rd,side='right')-1
  X,Z=pose(i)[-1,::2];ind=np.array([order[j]%256,order[j]//256])
  sig=struct.pack('<Iff',i,X,Z);ix=tail.find(sig)
  icon=tail.count(sig)
  idx=tail[maps[j]:maps[j+1]].find(sig)
  sym=struct.unpack_from('<I',tail,ix-4)[0] if ix>0 else None
  print(i,ind.tolist(),'celda',(np.asarray([X,Z])//48).astype(int).tolist(),'posición',np.round([X%48,Z%48],2),'icono',icon,sym,idx,'mapa',tail.count(struct.pack('<I',i)),'raiz',np.round(root(i),2))
if __name__=='__main__':inspect()
