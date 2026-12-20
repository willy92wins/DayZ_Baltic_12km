from lectura import *
def capas():
 val={}
 for k in ('vista','agua','gravaV','grava'):
  t=capa(k)
  v=raster(t,6141.,6141.,6,2048)
  print(k,(v>-75).sum())
  val[k]=v.astype('f4')
 np.savez_compressed(a0/'nod.npz',**val)
def pendiente():
 p=dict(np.load(a0/'nod.npz'))
 for x,z in [(7440,9816),(8046,7980),(9036,7944),(7986,90),(5334,6048)]:
  r,c=where(x,z);s=np.s_[r-2:r+3,c-4:c+5]
  print(x,z)
  v=p['vista'][s];a=p['agua'][s]
  print('altura sobre agua',np.round(np.where(v>-50,G0[s]-v,np.where(a>-50,G0[s]-a+20,99)),1))
  print('agua',np.unique(v).round(2)[:10])
  print('limites',np.packbits(limites()['reserva'][s],axis=1).T.tolist())
if __name__=='__main__':capas();pendiente()
