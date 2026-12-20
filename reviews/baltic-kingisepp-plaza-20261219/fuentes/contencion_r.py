"""Cara vista de los muros de la parcela del quiosco. A partir del perfil real de Kingisepp."""
import plaza as pk
from apoyos_r import *
from borde_calle_k import labio
from pathlib import Path
VIA=pk.T/'medidas1/vias.npz'
PIN_CAL='112459be7b77431427fd4742517bd0bcda40866c5fd99fb24417883dc166a6d1'
def levantar():
 from cotas_r import DAT,read,huellas,taller
 import io
 obs=read(DAT/'superficies.json')
 datos={}
 for j in [19395614,19395615,19395616,19395606,19395607,19395608,19395610]:
  o=next(w for w in obs if w['id']==j)
  b,h=huellas(dict(nombre=o['path'],m=np.asarray(o['matriz']),id=j))
  assert o['sha']==b['sha']
  for n,t in h.items():
   t[:,:,:2]=taller('K01',t[:,:,:2]);t[:,:,2]-=4.56
   datos[f'{j}_{n}']=t
 f=io.BytesIO()
 np.savez(f,**datos)
 assert pk.code(f.getvalue())==PIN_CAL
 pk.put(VIA,f.getvalue())
@lru_cache(None)
def orilla():
 if not VIA.exists():levantar()
 assert pk.sha(VIA)==PIN_CAL
 with np.load(VIA)as f:
  def borde(j):
   v=np.unique(f[str(19395000+j)+'_vis'].reshape(-1,3),axis=0)
   return v[v[:,2]>-.26]
  p=borde(615);q=borde(616)
  d=borde(608);e=borde(607);g=borde(606)
  r=np.concatenate([p[p[:,0]<32.1],p[(p[:,1]<-22.)],q[(q[:,1]<-25)&(q[:,0]<=40.667)],
    d[d[:,1]>-34][::-1],e[e[:,1]>-33][::-1][1:],g[(g[:,1]>-34.15)&(g[:,0]<4.)][::-1][1:]])
 # La curva exterior tiene nodos más al norte que el borde de la parcela.
 r=np.array([v for v in r if (v[1]<-15 or v[0]>34.9)])
 assert np.linalg.norm(r[0]-labio(18.22,-1))<.035,r[:3]
 r[0]=labio(18.22,-1)
 t=np.diff(r[:,:2],axis=0);u=np.linalg.norm(t,axis=1)
 assert u.min()>.44 and u.max()<3.35,(r,u)
 n=np.stack((t[:,1],-t[:,0]),1)/u[:,None]
 b=(n[:-1]+n[1:])/(1+np.sum(n[:-1]*n[1:],axis=1)[:,None])
 bis=np.c_[np.vstack((n[0],b,n[-1])),np.zeros(len(r))]
 # Enlazar exactamente con la sección del pretil existente. Final a ras.
 bis[0]=[0,-1,0]
 gnd=altura_k('K01',r[:,:2])
 assert min(r[:,2]-gnd)>.13 and max(r[:,2]-gnd)<3.15
 return r,bis,gnd
def rematar(m):
 r,bi,z=orilla()
 G=len(r)-1
 for i in range(G):
  m.group='Basamento del patio de la parada'
  a,b=r[i:i+2];u,v=bi[i:i+2]
  n=unit(cross(b-a,UP));lu=unit([*(b-a)[:2],0.])
  t=unit(b-a)
  # Paramento y albardilla con ingletes, canto en sombra y junta retranqueada.
  frente=a+.168*u;fin=b+.168*v
  A=frente.copy();B=fin.copy();A[2]=z[i]-.162;B[2]=z[i+1]-.162
  m.face([A,B,fin+.042*UP,frente+.042*UP],'sillarK',n)
  # concrete_old se oscurece en la base. No repetir el extremo negro sobre otro blanco.
  _,material,pos,uv=m.faces[-1]
  assert material=='base_muro'
  plano=(pos-A)@lu
  uv[:,0]=plano/3.92+(i*.71354)%1
  bajo=A[2]+((B[2]-A[2])/np.linalg.norm((B-A)[:2]))*plano
  alto=frente[2]+.046+((fin[2]-frente[2])/np.linalg.norm((fin-frente)[:2]))*plano-bajo
  uv[:,1]=.943-(pos[:,2]-bajo)/np.maximum(3.43,alto*1.14)*.993
  assert uv[:,1].min()>=.016 and uv[:,1].max()<1.
  a0=a+.013*u;b0=b+.013*v
  U0=a+.196*u;U1=b+.196*v
  al=.126*UP
  m.group='Pretil del patio de la parada'
  m.face([a0+al,b0+al,U1+al,U0+al],'sillarK',UP)
  m.face([a0-.055*UP,b0-.055*UP,b0+al,a0+al],'sillarK',-n)
  m.face([U0+.039*UP,U1+.039*UP,U1+al,U0+al],'sillarK',n)
  if m.lod<3:m.face([frente+.039*UP,fin+.039*UP,U1+.039*UP,U0+.039*UP],'grafitoK',-UP)
  if i==G-1:m.face([B,B-.155*v,b0+al,fin+al],'sillarK',t)
  # Sección de apoyo plana sobre cada plano tangente. La carretera ya cierra el trasdós.
  ring=np.array([a0,b0,fin,frente])
  ring[:,2]=a[2]+((ring-a)@lu)*(b[2]-a[2])/np.linalg.norm((b-a)[:2])+.115
  m.prism(ring,-UP*(max(a[2]-z[i],b[2]-z[i+1])+.33),None,'concrete')
  if m.lod==1:
   j,k=frente+n*.002,fin+n*.002
   m.face([j-.019*UP,j+.022*t-.019*UP,j+.022*t+al,j+al],'colaK',n)
   if min(a[2]-z[i],b[2]-z[i+1])>.62:
    fondo=min(a[2]-z[i],b[2]-z[i+1])
    pos=A+n*.007;longitud=np.linalg.norm((B-A)[:2])
    if i%4!=3:
     ancho=longitud*(.39+.22*(1.+cos(2.83*i)))
     origen=lu*((longitud-ancho)*(.47+.46*sin(i*1.37)))
     a1=pos+origen+.113*UP
     h=min(.615+.342*sin(1.71*i),fondo*.758)
     b1=a1+lu*ancho
     uv=uv_de('vertedero')[[3,2,1,0]]
     m.face([a1,b1,b1+UP*h*.794,a1+UP*h],'vertedero',n,uv)
    if i%3==0:
     j=frente+n*.009+t*.041
     h=fondo*(.44+.18*cos(i))
     m.face([j-UP*h,j+.277*t-UP*h,j+.277*t,j],'vertedero',n)
    # Drenajes en los paños altos. El chorreón alcanza la junta de tierra.
    if fondo>1.3 and i%3==1:
     c=pos+lu*(longitud*.61)+UP*(.636+.061*sin(i))
     for tono,d,l,h in [('cobreK',.004,.092,.069),('grafitoK',.009,.070,.05)]:
      base=c+n*d
      m.face([base-lu*l-UP*h,base+lu*l-UP*h,base+lu*l+UP*h,base-lu*l+UP*h],tono,n)
     centro=c-UP*.052+n*.002
     m.face([centro-.18*lu-UP*.603,centro+.18*lu-UP*.603,centro+.16*lu,centro-.16*lu],'vertedero',n)
  # Continuar la baranda en la calle elevada. El extremo bajo termina antes del giro a la tienda.
  if b[2]-z[i+1]>.6:
   p,q=a+.116*u,b+.116*v
   m.group='Barandas sobre el patio'
   m.prism([p+.118*UP-.026*n,q+.118*UP-.026*n,q+1.015*UP-.026*n,p+1.015*UP-.026*n],.052*n,None,'guard')
   for dh,w,tex in [(1.006,.067,'verdeK'),(.544,.046,'aceroK')]:
    if m.lod>2 and dh<.8:continue
    m.beam(p+dh*UP,q+dh*UP,w,w,tex,ends=False)
   postes=[q]
   if np.linalg.norm(p-q)>3.017 and m.lod<=2:postes.append((p+q)*.5)
   for X in postes:
    m.box(X+[-.036,-.036,.115],X+[.036,.036,1.052],'verdeK')
    if m.lod==1 and i%4==0:m.face([X-.041*lu+.038*n+.937*UP,X+.041*lu+.038*n+.937*UP,X+.041*lu+.038*n+.978*UP,X-.041*lu+.038*n+.978*UP],'cobreK',n)
 if m.lod<3:
  # Conservar los pies del alerce junto al pozo y despejar la llegada al bordillo.
  sembrar(m,[(19.7,-17.18,2.4,.336,-.167,6,.421),(22.317,-17.821,2.31,.378,-.234,8,.364),
   (9.1,-30.595,2.76,.39,.09,8,.522),(4.17,-31.136,3.519,.737,.09,7,.493),(-3.9,-32.141,2.583,.321,.1,5,.352),
   (37.18,-28.251,1.14,.271,-1.036,7,.491),(34.33,-31.157,1.336,.261,-.298,6,.35),(38.9,-33.114,.716,.3,-.438,5,.266)],797)
if __name__=='__main__':
 r,b,g=orilla()
 print(len(r),r.round(2).tolist())
