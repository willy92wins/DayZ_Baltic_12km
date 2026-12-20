from tPicos import *
def raycast(k,coords):
 d=shot(k,56.,785)
 eye,project,up=ray(k)
 for q in coords:
  delta=up(np.array(q).reshape(1,2))[0];delta/=np.linalg.norm(delta)
  a=np.linspace(0.,39.,1761)
  pos=eye+delta*a[:,None]
  arr=lambda mat:eval2(d,mat,pos[:,0],pos[:,2])
  X=arr(d['h']);W=arr(d['w']);F=arr(d['t'])
  it=np.nonzero(pos[:,1]<np.maximum(X,W))[0]
  if not len(it):continue
  j=it[0];x,y,z=pos[j]
  m=int(arr(d['owner'][0])[j]);loc=sh.Point(x,z)
  guard=defend(x,z,10.)
  print(q, np.round([x,z,y,F[j],X[j],W[j]],2),'T' if X[j]-F[j]<.008 else m,'lim',round(guard.distance(loc),2))
def inspeccion(n,x,z,L=13.,step=.08):
 d=tablero(x,z,L,comp,step)
 f=d['t'];g=d['h'];w=d['w'];U=d['u'];J=d['j']
 wet=w>g+.008;real=U>J+.008
 reg=defend(x,z,L*.77)
 print('guarda',sh.intersection(reg,sh.box(x-L*.5,z-L*.5,x+L*.5,z+L*.5)).simplify(.05).wkt[:330])
 print('relieve',[(i,j,round(float(ground[2047-j//6,i//6]),2))for i in range(round((x-L*.5)/6)*6,round((x+L*.5)/6)*6+2,6)for j in range(round((z-L*.5)/6)*6,round((z+L*.5)/6)*6+2,6)])
 stride=int(round(.28/d['step']))
 for q in ['area','pendiente']:
  a=np.where(wet,'~',np.where(g>f+.009,'+','.'))if q=='area' else np.array(list(' .:-+oX#'))[np.minimum(7,np.floor(np.hypot(*np.gradient(g,d['step']))*9)).astype(int)]
  a[wet&~real]='/';a[real&~wet]='u'
  if not reg.is_empty:a[sh.intersects_xy(reg,d['x'],d['z'])]='!'
  print(n,q)
  for j in range(0,len(a),stride):
   print(round(d['z'][j,0],1),''.join(a[j,::stride]))
if __name__=='__main__':
 cambios()
 if 'z'in sys.argv:
  raycast('ZT',[(200,363),(311,323),(460,280),(550,287),(593,320),(573,385)])
  raycast('ZS',[(996,393),(1100,375),(1150,415),(1250,389),(1290,414),(1110,489),(905,405)])
 if 'k'in sys.argv:
  raycast('KR',[(686,781),(463,513),(519,418),(550,329),(1108,329),(1180,319),(1270,277)])
 if 'a'in sys.argv:inspeccion(*sys.argv[sys.argv.index('a')+1:][:1],*map(float,sys.argv[sys.argv.index('a')+2:]))
