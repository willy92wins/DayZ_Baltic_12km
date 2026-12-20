from casos import *
def initial(k,v):return sh.from_wkb((P/f'inicial-{k}-{int(v)}.wkb').read_bytes())
def compare(k,g):
 db=dbs[1]
 a=initial(k,1);t,b=crop(k,db);w=wet(t,g,b,win[k])
 print('dist',sides(w,k)[0].distance(sides(w,k)[1]),'new',w.difference(a).area)
 for mask in ['humedal','isla','nucleo']:
  q=w.symmetric_difference(a).intersection(blocked(win[k],fixed[mask]))
  print(mask,q.area,np.round(q.bounds,3))
 print('isla real',w.symmetric_difference(a).intersection(land).area)
 islandtest(g)
 edge=shapearea(t).boundary
 print('borde',w.difference(a.buffer(.0001)).intersection(edge.buffer(.001)).length)
def calcZ():
 for pts in [[(1428,1158,2.52)],[(1422,1158,2.47),(1422,1164,2.44),(1428,1164,2.45)]]:
  g=grid.copy()
  for x,z,y in pts:g[where(x,z)]=y
  compare('Z1',g)
 print('poligonos')
 for i in [16817669]:
  print(model(i),len(fijos[fijos['model']==pool[i]['model']]))
  l=obj(i)
  for ld in l.lods:
   print(ld.resolution,len(ld.faces),ld.textures)
  print(np.unique(tri(l.lods[-1],pose(i)).reshape(-1,3),axis=0).round(2))
if __name__=='__main__':calcZ()
