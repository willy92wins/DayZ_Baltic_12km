from puertos import *
def blocked(win,mask=freeze,pad=3):
 x,z,r=win
 i,j=where(x,z);s=int(np.ceil(r/6))+3
 sel=np.s_[i-s:i+s+1,j-s:j+s+1]
 u,v=np.nonzero(mask[sel])
 X,Z=(j-s+v)*6,12282-(i-s+u)*6
 return sh.union_all(sh.box(X-pad,Z-pad,X+pad,Z+pad))
def river(db,k,grid=baseg,win=None):
 win=win or ventanas[k]
 return wet(db.local('laminas',*win),grid,db.local('lechos',*win),win)
def sides(w,k):
 parts=components(w)
 return [min(parts,key=sh.Point(casos[k][key]).distance)for key in ['ini','fin']]
def summarize(db,k,r=84):
 x,z,_=ventanas[k];win=(x,z,r)
 lock=blocked(win)
 w=river(db,k,win=win)
 a,b=sides(w,k)
 def vec(q):return ' '.join(map(str,np.round(q,2).tolist()))
 def pair(a,b):
  if a.is_empty or b.is_empty:return '-'
  c,d=ops.nearest_points(a,b);return f'{a.distance(b):.2f} {vec(c.coords[0])} {vec(d.coords[0])}'
 print(k, 'bruto',pair(a,b),'libre',pair(a.difference(lock),b.difference(lock)))
 for key,p in zip(['ini','fin'],[a,b]):
  free=p.difference(lock);pt=sh.Point(casos[k][key])
  print(key,'area',round(p.area,1),round(free.area,1),'bbox',vec(p.bounds),'a libre',round(pt.distance(free),1),'a seco desprotegido',round(p.distance(sh.box(x-r,z-r,x+r,z+r).difference(lock)),2))
 save(P/f'cauce-{k}.json',dict(w=w.wkb_hex,lock=lock.wkb_hex))
def checkSU():
 db=Inventory(kinds=['rail'])
 x,z,r=ventanas['SU']
 t,oid=db.local('rail',x,z,r,True)
 print('rail',[(int(i),names[fijos[fijos['ids']==i][0]['model']][-36:])for i in np.unique(oid)][:9])
 xy=np.linspace(casos['SU']['ini'],casos['SU']['fin'],401)
 y=lamina(t,xy);q=xy[y>0];h=suelo(baseg,*q.T);y=y[y>0]
 print('tren XZ',q.min(0).round(2),q.max(0).round(2),'rango Y',y.min().round(3),y.max().round(3),'suelo bajo',h.min().round(3),h.max().round(3))
if __name__=='__main__':
 c,v=layers0()
 for k in casos:summarize(c,k)
 checkSU()
