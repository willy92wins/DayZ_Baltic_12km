from sUnir import *
import mezcla51 as m
from PIL import Image
from curso25 import fade
old=read(root/'mezcla.json')
sectors={n:list(v.get('id',[]))for n,v in matsR.items()}
changes=set()
def cercanas(x,z,L):return otrosS(x,z,.51*L+.6)
def capas():
 cambios()
 rec=read(S/'comparado.json')
 for k,u in read(S/'modificados.json').items():
  i=int(k);r=rec[k];sel=r['sector']
  if not r['asignados']:continue
  # Cada cara luminosa conoce su propia tesela. El Zhelcha conserva además la franja R.
  for n,a in sectors.items():
   if n!=sel and i in a and i!=16817686:a.remove(i);changes.add(n)
  if i not in sectors[sel]:sectors[sel].append(i)
  changes.add(sel)
 assert len(sectors)==36 and all(len(v)>0 for v in sectors.values())
 m.sectors=m.grupos=sectors
 m.meseta=mes;m.nueva=orilla;m.extra=cercanas
 print('nuevas',sorted(changes),flush=True)
 for k in sectors:assert list(m.tilepos(k))==matsR[k]['esquina']
@lru_cache(None)
def r0():
 p=root/'pesos/riberas51_mask.png'
 assert sha(p)==old['producto']
 return np.asarray(Image.open(p).convert('RGB'))
def campo(k):
 x,z=m.tilepos(k)
 if k in editaN.nuevas:
  # Conservar la distribución a lo largo de los tramos. Dejar ver la arena clara detrás del árido.
  img=r0()[z:z+N,x:x+N].copy()
  img[:,:,0]=np.rint(img[:,:,0]*.544).astype('u1')
  meta=old['regiones'][k].copy()
  for j in ('ribera','junta'):
   a=meta[j]
   if a:meta[j]=[round(a[0]*.544,4),*a[1:]]
  meta.update(ajuste_R_canal1=.544)
  return img,meta
 if k not in changes:return r0()[z:z+N,x:x+N],old['regiones'][k]
 xx,zz,g,w,top,use,wet,d,t,st,name,h,weights=m.state(k,N)
 soil,grass,tall=weights
 dry=use&~wet
 assert dry.any() and wet.any()
 # Mezcla de grano fino junto al agua, capa aluvial de ancho variable y cubierta seca.
 # Las coordenadas de la orilla las da el contacto real, nunca el borde de un P3D.
 a=.45*np.sin(1.31*xx+.52*zz)+.33*np.cos(1.69*zz-.49*xx)+.22*np.sin(3.21*xx+2.7*zz)
 b=.46*np.cos(.91*xx-1.6*zz)+.29*np.cos(2.61*xx+1.31*zz)+.25*np.sin(5.42*xx-4.52*zz)
 c=.46*np.cos(.42*xx-.19*zz)+.32*np.sin(.31*zz+.75*xx)+.22*np.sin(1.4*xx+1.42*zz)
 lift=np.maximum(0,g-alturas(xx,zz))
 # Dar prioridad a la cubierta del terreno en el borde, incluso en los extremos truncados.
 close=1.-fade((t-.05)/(.95+.22*b))
 match=np.maximum(close,1.-fade((lift-.008)/.18))
 dist=ndi.gaussian_filter(d,.17/st)
 wash=1.-fade((dist+.30-.29*a-.19*c)/1.50)
 core=fade((.12-dist)/.6)
 higher=fade((dist-.17+.34*b+.18*c)/2.13)
 fringe=fade((dist+.35)/.82)*match
 s=ndi.gaussian_filter(soil,.37/st)
 p=ndi.gaussian_filter(np.clip(grass+tall,0.,1.),.37/st)
 window=fade((dist+.42)/1.4)
 # Variar la mezcla en las playas amplias para que no resulten bandas equidistantes.
 forest=(.18+.46*s+.09*c+.09*a)
 meadow=(.08+.45*p-.055*b-.04*a)
 wood=window*(.11+.87*higher)*forest
 green=window*(.2+.80*higher)*meadow
 wood=wood*(1.-fringe)+fringe*(.92*soil+.025)
 green=green*(1.-fringe)+fringe*(.87*np.clip(grass+tall,0.,1.)+.022)
 stone1=np.clip((.65+.08*b+.04*c)*wash+.18*core+.06*(1.-higher),0,1.)*(1.-fringe)
 # El sedimento aclara en seco. La transición a la cubierta sigue la orilla irregular.
 playa=fade((dist+.30+.13*b+.15*c)/.858)
 stone1*=1.-.53*playa
 ext=fade((dist-.03+.15*c+.263*a)/1.30)*(1.-fringe)
 wood+=ext*(.18*s+.04)
 green+=ext*(.226*p+.049)
 rgb=np.maximum(0,np.stack([stone1,wood,green],axis=-1))
 rgb=ndi.gaussian_filter(rgb,(.76,.76,0.))
 rgb/=np.maximum(1.,np.sum(rgb,axis=-1,keepdims=True))
 band=dry&(t<.22)&(d>.42)
 mid=dry&(d<.4)
 assert mid.any() or dry.any()
 def mix(who):return np.round(rgb[who].mean(0),4).tolist()if who.any()else None
 stats=dict(id=sectors[k],centro=[float(v)for v in mes(k)[:2]],lado=mes(k)[2],paso=st,esquina=list(m.tilepos(k)),capa=name,sha_capa=h,vecinos=sorted(set(reach(*mes(k)[:2],mes(k)[2]/2))|set(cercanas(*mes(k)))),seca_m2=round(float(dry.sum()*st*st),2),junta=mix(band),ribera=mix(mid),sumergido=mix(wet&(d<-.5)),n_junta=int(band.sum()))
 return np.rint(rgb*255).astype('u1'),stats

def escribir():
 capas();m.field=campo
 if not(S/'mezcla.json').exists():m.write_assets(S)
 wt=read(S/'mezcla.json')
 assert wt['mundo']==sha(S/'baltic_trial.wrp')and wt['rvmat']==old['rvmat']
 assert wt['mascara']==sha(S/'project'/pesos)and wt['mascara']!=old['mascara']
 assert all(wt['regiones'][k]['id']==ls for k,ls in sectors.items())
 assert sha(root/'project'/pesos)==old['mascara']
 enlace(root/'project'/capaN,S/'project'/capaN)
 enlace(D/'Sc/project'/arena,S/'project'/arena)
 assert all(sha(D/k/'project'/arena)==sha(S/'project'/arena) for k in ('Ssu2','Sb','Sc','Sd'))
 meta=dict(ligera=sha(S/'project'/capaN),arena=sha(S/'project'/arena),archivo=arena,sectores=sorted(changes),teselas=len(sectors),recursos={})
 for t in re.findall(r'texture="(dz\\[^"]+)"',(S/'project'/arena).read_text('ascii')):
  meta['recursos'][t]=sha(V/t)
 save(S/'orlasS.json',meta)
if __name__=='__main__':escribir()
