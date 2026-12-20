from vanos import *
ids120=[*range(19398358,19398361),*range(19398376,19398385)]
def bases():
 p=pose(16833336)
 a=np.vstack([only('firme',i)for i in ids120])
 t=np.vstack([np.repeat([i],len(only('firme',i)))[:,None]for i in ids120]).ravel()
 assert len(t)==len(a)
 # Aproximación por debajo de los dos accesos. La coronación de la calzada manda en todos los puntos.
 b=a[:,:,::2]
 x,z=np.meshgrid(*[np.arange(min0-6,max0+7,1.18)for min0,max0 in zip(b.min((0,1)),b.max((0,1)))])
 q=np.c_[x.ravel(),z.ravel()]
 closest=sh.STRtree(sh.polygons(b)).nearest(sh.points(q))
 lines=sh.shortest_line(sh.points(q),sh.polygons(b[closest]))
 d=sh.length(lines)
 pt=sh.get_coordinates(lines).reshape(-1,2,2)[:,1,:]
 near=a[closest];u=near[:,1]-near[:,0];v=near[:,2]-near[:,0]
 nor=np.cross(u,v)
 assert (abs(nor[:,1])>1.e-10).all()
 v0=near[:,0]
 y=v0[:,1]-np.sum(nor[:,::2]*(pt-v0[:,::2]),axis=1)/nor[:,1]
 inside=lamina(a,q);mask=inside>0;y[mask]=inside[mask]
 f=suelo1(q)
 r=np.c_[q[:,0],y,q[:,1]]
 work=(r-p[3])@p[:3].T
 # No invadir el vano, la orilla ni las entradas de agua.
 left=abs(work[:,0]);clear=fade((left-7.5)/1.52)
 slope=.51+.056*np.sin(q[:,0]*.68+q[:,1]*.36)+.047*np.cos(q[:,1]*.53)
 fill=y-.177-np.maximum(0,d-.61)*slope
 fall=np.minimum(1,fade((6.03-d)/1.45))*clear*fade((f-2.95)/2.8)
 y0=(fill-(f-.12))*fall+f-.12
 y0=np.minimum(y0,f+2.6)
 y0=np.where(fall<.03,f-.19,y0)
 r[:,1]=y0
 ix=st31.strip_faces(*x.shape)
 above=y0-f
 ix=ix[(above[ix].max(1)>.001)&(left[ix].min(1)>6.11)&(f[ix].min(1)>2.1)]
 out=r[ix]
 # El relleno no puede sobresalir por la calzada. Verificación contra los triángulos originales.
 sample=np.einsum('ic,tcd->tid',np.array([[u/5,v/5,1-(u+v)/5]for u in range(6)for v in range(6-u)]),a).reshape(-1,3)
 for j in range(4):
  top=lamina(out,sample[:,::2])
  sel=top>sample[:,1]-.061
  if not sel.any():break
  qix=sh.STRtree(sh.polygons(out[:,:,::2])).query(sh.points(sample[sel][:,::2]),predicate='intersects')
  dv=np.zeros(len(q))
  for k,i0 in zip(*qix):dv[ix[i0]]=np.maximum(dv[ix[i0]],(top[sel][k]-sample[sel][k,1])+.068)
  r[:,1]-=dv;out=r[ix]
 assert np.max(lamina(out,sample[:,::2])-sample[:,1])<-.05
 lake=localT('agua',*foto['A120'],79)
 assert not np.any(lamina(lake,out[:,:,::2].reshape(-1,2))>suelo1(out[:,:,::2].reshape(-1,2)))
 dt=sh.STRtree(sh.polygons(b)).nearest(sh.points(out[:,:,::2].mean(1)))
 print('terraplen',len(out),np.round((out[:,:,1]-suelo1(out[:,:,::2].reshape(-1,2)).reshape(-1,3)).max(),2),Counter(map(int,t[dt])))
 return {i:out[t[dt]==i]for i in ids120 if np.any(t[dt]==i)}
def montar(d):
 pasoT();preparo(d)
 out={};fill=bases()
 for i,faces in fill.items():
  m=ml(i);h,g,rd=m.lods;p=origen(i)
  assert np.allclose(pose(i)[:3],np.eye(3))
  tria(h,faces,p,bed,scale=3.78)
  # Los cuerpos son macizos hasta enterrar el pie. La dirección del tráfico no cambia.
  for t in faces:
   drop=max(.42,np.max(t[:,1]-suelo1(t[:,::2]))+.34)
   st31.add_prism(g,t-p,len(g.selections)+1,depth=drop)
  v=points(g);vertices(h,[v.min(0),v.max(0)])
  setbounds(h,centro(i))
  out[i]=save_model(d,i,m,cauce='TaludA120',triangulos=len(faces))
 i=16833337
 r=grupo()[i];m=py.P3D(io.BytesIO(arch(r,True).read_bytes()))
 tint=r'dz\structures\data\wood\wood_brown_co.paa'
 assert len(data(tint.replace(chr(92),'/')))>1000
 for f in m.lods[0].faces:
  if f.texture==timber:f.texture=tint
 out[i]=save_model(d,i,m,path=nuevo(i),pilares=14,conjunto='A120',apoyos=r['apoyos'])
 finish(d,out)
 for i,r in out.items():
  if i==16833337:continue
  b=arch(r|dict(serie=d.name)).read_bytes();od0=load(i,b)
  def canon(t):return sorted(tuple(x)for x in t.reshape(len(t),9))
  h=materialize(od0,pose(i),model(i))['firme']
  assert canon(h)==canon(only('firme',i)),(i,len(h),len(only('firme',i)))
 print('Firme original comprobado')
if __name__=='__main__':montar(D/sys.argv[1])
