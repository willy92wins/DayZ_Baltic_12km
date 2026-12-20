from ahorro import *
def cartografia(sc,buf,ix,t):
 orden=vv.tile_order()
 objetos=np.r_[sc['object_tiles'].ravel()[orden],len(ob)*64].astype('i8')
 mapas=np.r_[sc['map_tiles'].ravel()[orden],sc['map_size']].astype('i8')
 assert min(np.diff(objetos))>=0 and min(np.diff(mapas))>=0 and not (objetos%64).any()
 with WRP.open('rb') as f:f.seek(sc['offset']+ob.nbytes);orig=f.read()
 assert len(orig)==sc['map_size']
 mod=bytearray(orig)
 counts=Counter();mal=[]
 js=np.searchsorted(objetos,ix[t].astype('i8')*64,side='right')-1
 rangos=[]
 for i,j in zip(ix[t],js):
  a,b=mapas[j:j+2]
  p=ob['matrix'][i,9::2];nuevo=buf['matrix'][i,9::2];id1=int(ob['ids'][i])
  assert np.array_equal(np.floor(p.astype(float)/48),[orden[j]%256,orden[j]//256])
  firma=struct.pack('<Iff',id1,*p)
  ubic=orig.find(firma,a,b)
  if ubic<0:
   mal.append((int(i),id1,ns[ob['model'][i]],int(orig.count(struct.pack('<I',id1),a,b))))
   continue
  assert ubic>=a+4 and orig.find(firma,ubic+1,b)<0
  clase=struct.unpack_from('<I',orig,ubic-4)[0]
  counts[str(clase)]+=1
  assert clase in (0,1,2,22), (int(i),id1,clase)
  struct.pack_into('<ff',mod,ubic+4,*nuevo)
  rangos.append((ubic-4,id1,int(i),clase))
 print('símbolos',counts,'sin firma',len(mal),mal[:7],flush=True)
 assert not mal
 previo=0
 for pos,ident,i,clase in sorted(rangos):
  assert pos>=previo and orig[previo:pos+8]==mod[previo:pos+8]
  assert struct.unpack_from('<IIff',mod,pos)==(clase,ident,*buf['matrix'][i,9::2])
  previo=pos+16
 assert mod[previo:]==orig[previo:]
 return bytes(mod),dict(antes=code(orig),despues=code(mod),puntos=sum(counts.values()),clases=counts,otras_variaciones=0)
if __name__=='__main__':
 sc=cabecera(WRP)[1]
 with np.load(C/'vegetacion.npz')as n:
  buf=ob.copy();buf['matrix'][n['ix'],9:]=n['nuevo']
  cartografia(sc,buf,n['ix'],n['traslado'])
