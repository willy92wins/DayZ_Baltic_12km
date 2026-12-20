from montar import *
@lru_cache(None)
def geometria(k):
 q=cat()[k];path=DZ.parent/q['path']
 assert sha(path)==q['sha']
 return od.ODOL.from_bytes(path.read_bytes(),strict=True)
def desnivel(o,h,t):
 m=geometria(o.k)
 v=vertices(m.lods[0],matriz(o.q['centro']))
 u=mundo(o,t['matrix'],v)
 dy=u[:,1]-coords(h,xz(u))
 return v,u,dy
def rueda(o,h,t):
 v,u,dy=desnivel(o,h,t)
 # Puntos más bajos por cuarto de chasis. Una rueda ausente no se considera un apoyo.
 parte=np.array([v[:,0]>o.c[0],v[:,2]>o.c[2]]).astype(int).T
 nums=parte@[1,2]
 return [[float(v[nums==num,1].min()),float(np.min(dy[nums==num]))]for num in range(4)]
def examen(caja):
 h,g=firme();a=traer()
 reg=read(TALLER/caja/'registro.json')
 faltan=[];rud=[]
 for q in a:
  if q.futuro:continue
  t=reg[q.ref]
  if q.k.startswith('wreck_'):
   ru=rueda(q,h,t);rud.append((q.ref,[(round(p,3),round(r,3))for p,r in ru]))
  if not q.permanente and q.uso not in ('calle','carga','barca','detalle'):continue
  v,u,dy=desnivel(q,h,t)
  if dy.min()>.012: faltan.append((q.ref,q.k,round(float(dy.min()),3)))
  if q.ref in ('Ps2','Ps3','Ps1','P-a31','P-a32','Ps4','Ps5','Bs2','Us1'):
   print(q.ref,q.k,'base',np.round([v[:,1].min(),dy.min()],3),'zonas',[(int(((dy<.02)&((v[:,2]>q.c[2])==j)).sum()))for j in range(2)],'contactos',len(q.q['puntos']))
 print('vehículos',rud)
 print('sin contacto',len(faltan),faltan[:24])
if __name__=='__main__':examen(sys.argv[1])
