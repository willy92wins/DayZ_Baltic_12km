from curso25 import *
from suelo51 import aplicar
from obra51 import nueva,meseta
def reshape(c,L,r,Q,shape,spacing):
 s,H,F=bed(c,L,r,Q)
 y=level(s.clip(0,L),L);rs=r(s.clip(0,L))
 d=lens(Q-c(s))
 patch=np.maximum(F,H)
 # Distancia al agua en planta. Las curvas cerradas no deben duplicar las normales.
 norm=cv(un(c(s,1)))
 pos=np.sum((Q-c(s))*norm,axis=1)
 abs0=r(s.clip(0,L)).mean(1)
 wet=(np.abs(pos-rs[:,1]+abs0)<abs0)&(d<2.8)&(s>0)&(s<L)
 wet&=np.abs(pos)>d-.12
 away=ndi.distance_transform_edt(~wet.reshape(shape))*spacing
 near=away.ravel()
 # Prolongar el pie seco hasta que la ladera original ascienda por encima del agua.
 x,z=Q.T
 drift=.019*np.cos(.93*x-.47*z)+.011*np.sin(.71*z+.38*x)+.016*np.cos(1.47*z+.84*x)
 v=np.maximum(near-.29,0.)
 slope=np.clip(.061+.029*np.sin(.47*z-.14*x)+.016*np.cos(.27*z+.43*x),.027,.109)
 wanted=y+.088+slope*v+drift
 wanted=np.minimum(F+.60,wanted)
 weights=fade((near-.24)/.78)*fade((s-1.6)/2.9)*fade((L-s-1.24)/3.)*(1-fade((near-3.85)/2.3))
 active=(s>.25)&(s<L-.56)&(near<6.2)
 grid=lambda u:u.reshape(shape)
 blur=lambda a,t:ndi.gaussian_filter(grid(a),t/spacing,mode='nearest').ravel()
 proposed=np.maximum(F,wanted)
 # Unir al terreno usando su propia pendiente, incluido el pie de la ladera en los dos recodos.
 ramp=np.minimum(proposed+.065,blur(proposed,.59))
 ramp=np.clip(ramp,F,F+.61)
 edge=(1.-fade((near-3.)/2.5))*(1.-fade((F-wanted-.02)/.24))
 roof=F+(ramp-F)*edge
 roof+=np.maximum(0.,np.minimum(.042,blur(roof,.61)-roof))*fade((near-.37)/.8)
 roof=np.where(roof<F+.008,F-.036,roof)
 # Conservar la cota del cauce y del tablero de agua incluso en el anillo enterrado.
 target=(1.-weights)*H+weights*roof
 sub=(np.abs(pos-rs[:,1]+abs0)<abs0+.2)&(d<2.99)&(s>0)&(s<L)&(abs(pos)>d-.18)
 target[sub]=H[sub]
 target=np.maximum(F-.071,target)
 # Enmascarar huecos entre caras del terreno, jamás extremos de una pieza de agua.
 use=((target>F+.002)|(H>=F-.054)&(near<.68))&active
 use=use|(((s>-.79)&(s<L+.94)&(H>F-.054))&((weights<.995)|(near<.89)))
 return s,target,F,ndi.binary_dilation(grid(use),iterations=2)
def shell(spacing=.331):
 aplicar();c,L,r=series()
 breaks=np.r_[0,8.52,12.69,17.90,23.,28.10,L-34.8,L-29.55,L-24.8,L-17.9,L-13.3,L-8.,L-3.08,L]
 x=12160.+np.arange(-6,201)*spacing;z=8134.+np.arange(-8,154)*spacing;X,Z=np.meshgrid(x,z);Q=np.c_[X.ravel(),Z.ravel()]
 ss,H,F,use=reshape(c,L,r,Q,X.shape,spacing)
 assert not any([use[0].any(),use[-1].any(),use[:,0].any(),use[:,-1].any()])
 tris=gridfaces(len(z),len(x))
 tris=tris[use.ravel()[tris].any(1)]
 bed3=np.c_[Q[:,0],H,Q[:,1]]
 bed3[~use.ravel(),1]=np.minimum(bed3[~use.ravel(),1],F[~use.ravel()]-.09)
 k=np.searchsorted(breaks[1:-1],ss[tris].mean(1))
 groups={}
 for j,i in enumerate(c25):
  g=bed3[tris[k==j]]
  w=nueva(i)[1];groups[i]=(g,w,g,nueva(i)[3])
 return groups
def analyse(grp):
 print('n',sum(len(q[0])for q in grp.values()),[len(a[0])for a in grp.values()],'maxdy',max(np.max(np.ptp(v[0][:,:,1],axis=1))for v in grp.values()))
 result(grp)
 old=np.vstack([nueva(i)[0]for i in c25])
 new=np.vstack([t[0]for t in grp.values()])
 x,z,width=meseta('GIRO');print('UV',np.max(abs((new[:,:,::2]-[x,z])/width)),flush=True)
 a=scene(12195,8157,70,716,nueva,add=[*c25,16828857])
 b=scene(12195,8157,70,716,lambda i:grp[i]if i in grp else nueva(i),add=[*c25,16828857])
 for key,other in [('w','h'),('u','j')]:
  wet=lambda d:d[key]>d[other]+.008
  p=wet(a);q=wet(b)
  print(key,'delta',int((p^q).sum()),'wet_area',round(p.sum()*a['step']**2,3),'topología',ndi.label(p)[1],ndi.label(q)[1])
 for d in (a,b):
  w=d['w']>d['h']+.008
  z=d['h']
  depth=ndi.distance_transform_edt(~w)*d['step']
  close=(depth>0)&(depth<2.50)
  slope=np.hypot(*np.gradient(z,d['step']))
  crests=(z-ndi.grey_erosion(z,size=(13,13)))
  print('talud',np.percentile(slope[close],[50,95,99,100]).round(3),'cambio',np.percentile(crests[close],[50,95,99,100]).round(3))
 folder=D/'N25'
 folder.mkdir(exist_ok=True)
 for i,parts in grp.items():np.savez(folder/(str(i)+'.npz'),*parts)
if __name__=='__main__':analyse(shell())
