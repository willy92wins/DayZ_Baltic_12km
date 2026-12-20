from rural import *
def ver(nombre,salida,res=1350):
 im=vista(mapa(),res,False)
 dr=ImageDraw.Draw(im);q=12288/im.width
 for i,p in ejes.items():
  coords=((p*[1,-1]+[0,12288])/q).reshape(-1).tolist()
  dr.line(coords,'#dbaf6d',1)
 for e in read(D/nombre):
  t=np.asarray(e['p']);a=(((t*[1,-1]+[0,12288]))/q)
  dr.line(a.ravel().tolist(),'#113946',4);dr.line(a.ravel().tolist(),'#41f3d9',2)
  rotulo(dr,*a[0],e['id'],'#90ffe2',12)
 im.save(D/salida,quality=95)
if __name__=='__main__':ver(sys.argv[1],sys.argv[2],int(sys.argv[3]))
