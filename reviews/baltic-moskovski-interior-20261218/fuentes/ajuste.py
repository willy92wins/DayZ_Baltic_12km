"""Elimina solo caras encerradas y resuelve las juntas coplanares rectangulares."""
from fabrica import *
def corte(rect,mask,tol=.00002):
 a,b,c,d=rect
 x,y,X,Y=mask
 x=max(a,x);y=max(b,y);X=min(c,X);Y=min(d,Y)
 if X-x<tol or Y-y<tol:return [rect]
 out=[]
 if d-Y>tol:out.append((a,Y,c,d))
 if y-b>tol:out.append((a,b,c,y))
 if c-X>tol:out.append((X,y,c,Y))
 if x-a>tol:out.append((a,y,x,Y))
 return out
def filtrar(m):
 plano=collections.defaultdict(list)
 bloque=coords(m.bloques)
 a,b=bloque[:,0,:],bloque[:,1,:]
 for i,(g,k,p,uv)in enumerate(m.faces):
  if k=='vidrio'or len(p)!=4:continue
  ext=np.ptp(p,axis=0)
  c=ext.argmin()
  if ext[c]>.000001 or np.max(np.sum(abs(p-np.roll(p,1,axis=0))>.000001,axis=1))!=1:continue
  u,v=[j for j in (0,1,2)if j!=c]
  r=p.min(0);s=p.max(0)
  signo=1 if normal(p)[c]>0 else -1
  plano[c,round(p[0,c],6),signo,u,v].append((i,(r[u],r[v],s[u],s[v])))
 resto={}
 for (c,h,d,u,v),lst in plano.items():
  zz=h+d*.000012
  idx=np.nonzero((a[:,c]<zz)&(b[:,c]>zz))[0]
  r=np.concatenate([a[idx][:,[u,v]],b[idx][:,[u,v]]],axis=1)
  proyectados=[]
  for i,q in reversed(lst):
   g,tex,p,uv=m.faces[i]
   masks=[]
   if len(r):
    ids=np.flatnonzero((r[:,0]<q[2])&(r[:,1]<q[3])&(r[:,2]>q[0])&(r[:,3]>q[1]))
    masks=r[ids]
   # No subdividir tabiques cuando una simple ocultación interna ya basta.
   piezas=[q]
   for o in masks:
    if not piezas:break
    piezas=[pub for it in piezas for pub in corte(it,o)]
    if len(piezas)>18:break
   if not piezas:
    resto[i]=[]
    continue
   piezas=[q]
   for o in proyectados:
    if not piezas:break
    piezas=[pub for it in piezas for pub in corte(it,o)]
   proyectados.append(q)
   if len(piezas)==1 and piezas[0]==q:continue
   caras=[]
   if len(piezas):
    orig=np.column_stack([p[:,u],p[:,v],np.ones(4)])
    sol=np.linalg.lstsq(orig,uv,rcond=None)[0]
    assert np.abs(orig@sol-uv).max()<.000001,(g,tex)
    for x,y,X,Y in piezas:
     s=p.copy()
     s[:,u]=np.clip(s[:,u],x,X);s[:,v]=np.clip(s[:,v],y,Y)
     t=np.column_stack([s[:,u],s[:,v],np.ones(4)])@sol
     assert normal(s)@normal(p)>.999
     caras.append((g,tex,s,t))
   resto[i]=caras
 m.faces=[f for i,f0 in enumerate(m.faces)for f in resto.get(i,[f0])]
 return m
