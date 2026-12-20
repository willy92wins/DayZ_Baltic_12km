from oleaje import *
def afinar():
 original=np.load(C/'ho.npy');antes=final()
 s=np.s_[258:280,1159:1188];original[s]=antes[s]
 sel,todo,dc,zona,nivel,real=seleccion()
 mask=sel&(zona==1)&(abs(dc)<18)&~campo['isla']&~campo['nucleo']
 a=read(D/'ho_litoral.json')['picos']
 puntos=np.array([v['xz']for v in a if v['costa']==1 and not v['lim'] and v['giro']>40.])
 tree=cKDTree(puntos)
 mb=np.flatnonzero(mask);mask.ravel()[mb]=tree.query(nodos(mb))[0]<28.
 mask[s]=False
 fin=multinivel(original,mask,original,True)
 # No exponer ni cubrir ninguna parcela adicional con aguas altas o con la lámina media.
 for y in [.65,.70,.75,.80,.85,1.]:
  print('topología',y,piezas(fin,y)[1][0],piezas(h,y)[1][0],flush=True)
 a=litoral_total(fin);(D/'hp_litoral.json').write_bytes(enc(a))
 escribir('hp',fin)
if __name__=='__main__':afinar()
