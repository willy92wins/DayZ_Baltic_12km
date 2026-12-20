from finalizar_arena import *
from ajuste3 import sets,evaluar,sumar
from scipy.ndimage import label
def catalog(*series):return {int(i):r|dict(serie=name)for name in series for i,r in read(D/name/'resultado.json').items()}
def bounds(a,b):
 assert len(a)==len(b) and len(a)
 # Comparar conjuntos de caras sin depender de su orden en el fichero.
 m=b.mean(1)
 d,idx=cKDTree(m).query(a.mean(1))
 err=np.max(abs(np.sort(b[idx],axis=1)-np.sort(a,axis=1)))
 assert np.max(d)<.00014 and err<.00028,(np.max(d),err)
 return float(err)
def medir(x,z,r,ids,cat,T,step=.20):
 n=int(r/step);rx=np.arange(-n,n+1)*step
 xx,zz=np.meshgrid(rx+x,z-rx)
 ns=len(xx);report={}
 for key,bk in [('vista','gravaV'),('agua','grava')]:
  def read_gravel():
   t,ii=zonaT(bk,x,z,r+3,True)
   return raster(t,x,z,step,ns),raster(np.vstack([t[~np.isin(ii,ids)]]+[cat[i][bk] for i in ids]),x,z,step,ns)
  old,new=read_gravel()
  w=raster(zonaT(key,x,z,r+3),x,z,step,ns)
  orig=w-np.maximum(old,suelo(G0,xx,zz));final=w-np.maximum(new,suelo(T,xx,zz))
  def cn(wet,th=35):return int(sum(np.bincount(label(wet)[0].ravel())[1:]>th))
  # Comparar los enlaces entre los tramos centrales originales, no sólo el número de componentes nuevos.
  gel=orig>.012;nw=final>.012
  d=edt(gel)*step;core=(d>=1.92)&(orig>.26);loss=(core&~nw)
  oa,count=label(gel);na=label(nw)[0];lost=0
  for k in range(1,count+1):
   vals=na[core&(oa==k)]
   if len(vals)<18:continue
   lost+=int(np.sum(np.bincount(vals)[1:]>10)>1)
  report[key]=dict(antes=cn(gel),despues=cn(nw),nucleo=int(core.sum()),seco=int(loss.sum()),divisiones=lost,ancho_perdido=float(d[gel&~nw].max(initial=0)),muestras=int(nw.sum()))
  assert not lost,(key,x,z,report)
 return report
def repasar(box,series):
 T=np.load(D/'ribazos/relieve.npy')
 lista=catalog(*series)
 cat={i:objnew(i,r) for i,r in lista.items()}
 info={};check={}
 for i,r in lista.items():
  b=cat[i];d={}
  for k in ['vista','agua']:
   s,ii=zonaT(k,*pose(i)[3,::2],80,True)
   d[k]=bounds(s[ii==i],b[k])
  info[i]=d
 for i,(x,z,r,n) in sitios.items():
  if i not in cat:continue
  t=cat[i]
  d=bounds(t['gravaV'],t['grava'])
  v=medir(x,z,r+3,[i],cat,T)
  print(i,n,round(d,5),[(q['antes'],q['despues'],q['seco'],round(q['ancho_perdido'],2)) for q in v.values()])
  check[n]=v|dict(ajuste=d)
 for title,x,z,ids in sets:
  a=sector(x,z,66)
  log=evaluar(a,sumar(a,cat,ids),ids,T)
  report=medir(x,z,24.,ids,cat,T)
  print(title,report)
  check[title]=report|dict(vuelos=log)
 assert len(lista)==len(info)==len(cat)
 save(box/'lectura.json',dict(agua=info,areas=check))
 print('modelos',len(lista),'max error agua',max(max(x.values())for x in info.values()))
if __name__=='__main__':repasar(D/sys.argv[1],sys.argv[2:])
