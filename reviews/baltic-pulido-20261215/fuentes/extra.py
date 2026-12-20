from paradas import *
def ampliar():
 q=read(P/'rutaE.json');places=read(P/'lugares.json');out={}
 g=findcam('ZGIRO',1427.1,1140.62,None,(1.2,.84),11)
 h=findcam('T106B',11448,6819,None,(.65,.84),12.)
 q.insert(2,g);q.insert(next(j for j,r in enumerate(q)if r['id']=='T106')+1,h)
 for k,v in places.items():
  if k in ['ZGIRO','T106B']:continue
  out[k]=v
  if k=='ZPUNTA':out['ZGIRO']=['Zhelcha','Codo aguas arriba']
  if k=='T106':out['T106B']=['Tigoda','Tigoda · Talud exterior']
 assert len(q)==27 and len(out)==46
 save(P/'rutaG.json',q);save(P/'lugares.json',out)
if __name__=='__main__':ampliar()
