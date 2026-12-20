from limpieza_superficie import *
def medir_hierba(path):
 arr=np.memmap(path/'m0.dxt',dtype='B',mode='r',shape=(3072,3072,16))
 sitios=read(D/'embarque2/obra.json')['objetos']
 for k,v in sitios.items():
  a,b=np.array([v['inicio'],v['fin']]);f=unit(b-a);g=perp(f)
  p=(a+b)*.5
  c,r=np.floor((p*[1,-1]+[0,12288])/4).astype(int)
  i,j=c-3,r-3
  pixel=decode(arr[j:j+6,i:i+6],0xff05)
  Z,X=np.mgrid[0:24,0:24]
  q=np.stack([X+4*i+.5,12288-Z-4*j-.5],2);dt=q-a
  cc=dt@f;dd=abs(dt@g)
  norma=np.hypot(dd,np.maximum(np.maximum(-cc,cc-v['largo']),0))
  tile=pixel[:,:,:3].astype(int).sum(2)
  print(v['nombre'],p,[(r,int(tile[norma<=r].max()),int(np.sum((tile>=45)&(norma<=r))))for r in(1.09,1.55,2,2.4,3)],flush=True)
  arm=' .+xXMo'
  for l in range(24):
   print(''.join(('*'if tile[l,x]>=45 else '_')if norma[l,x]<1.1 else arm[np.searchsorted([11,45,95,160,230,256],tile[l,x])]for x in range(24)))
  print('árboles próximos',[(tipos[i],np.round(xz[i],1).tolist())for i in np.flatnonzero(leng(xz-p)<5.4)][:10])
if __name__=='__main__':medir_hierba(D/sys.argv[1])
