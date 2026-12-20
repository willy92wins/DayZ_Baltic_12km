from comprobar import *
g=np.load(U/'alturas_finales.npy')
def check():
 info=read(U/'uniones.json')
 p=next(x for x in zones1 if x[0]['n']==86)
 v,ss=readw(86,'vista')
 for side in ['ini','fin']:
  a=sh.Point(info['VR'][side])
  old=components(readw(86)[0])[0 if side=='ini' else 1]
  print(side,sorted((round(y.distance(a),3),i,round(y.intersection(old).area,3),round(y.area,3))for i,y in enumerate(components(v)))[:5])
 lock=['firme','tren','apoyos','reserva','humedal','ambiental','navegable']
 masks2=np.logical_or.reduce([fixed[k]for k in lock])
 tdb=compiled()
 data=[]
 for i,db in enumerate(tdb):
  old=Visual('vista' if i else 'contacto')
  a,b,_=old.db['laminas']
  for key,ts in db.extra.items():
   footprint=area(flat(ts)).difference(area(flat(a[b==key])))
   x,z,x1,z1=footprint.bounds
   if footprint.is_empty:continue
   sel=np.s_[int(2047-z1//6)-3:int(2047-z//6)+4,int(x//6)-3:int(x1//6)+4]
   ind,ind2=np.nonzero(masks2[sel])
   if not len(ind):
    data.append([i,key,0,0]);continue
   ij=(ind+sel[0].start,ind2+sel[1].start)
   xx,zz=ij[1]*6,12282-ij[0]*6
   h=sh.intersection(footprint,sh.box(xx-3,zz-3,xx+3,zz+3))
   sz=float(sh.area(h).sum())
   water=sh.Polygon()
   if sz>.00001:
    lim=(float(x+x1)*.5,float(z+z1)*.5,max(x1-x,z1-z)*.5+7)
    water=evaluar(db,g,lim).intersection(sh.union_all(h)).difference(evaluar(old,g0,lim))
    print('contorno',sh.union_all(h).bounds,water.bounds)
    print('solape',i,key,round(sz,4),round(water.area,4),[k for k in lock if np.any((sh.area(h)>1e-7)&fixed[k][ij])])
   data.append([i,key,sz,water.area])
 save(U/'proteccion_agua.json',data)
 print('capas',len(data))
if __name__=='__main__':check()
