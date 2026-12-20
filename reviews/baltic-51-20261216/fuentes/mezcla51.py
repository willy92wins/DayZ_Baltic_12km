from obra51 import *
sectors=grupos
mat,mask=mats
import subprocess as sp,_winapi
from PIL import Image
dim=4096
N=672
def tilepos(k):
 j=list(sectors).index(k)
 return 32+(j%6)*N,32+(j//6)*N
def state(k,N):
 x,z,width=meseta(k)
 d=scene(x,z,width,N,nueva,list(extra(x,z,width)))
 xx,zz=d['x'],d['z'];g=d['g'];v=d['w'];top=d['h']
 st=d['step'];own=d['owner'][0];use=(g>d['t']-.001)&np.isin(own,grupos[k])
 wet=v>top+.008
 name,h,m=land(xx,zz)
 ds=(edt(~wet)-edt(wet))*st
 t=(edt(use)-edt(~use))*st
 return xx,zz,g,v,top,use,wet,ds,t,st,name,h,m
def field(k):
 xx,zz,g,w,top,use,wet,d,t,st,name,h,m=state(k,N)
 soil,grass,tall=m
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
 rgb=np.maximum(0,np.stack([stone1,wood,green],axis=-1))
 rgb=ndi.gaussian_filter(rgb,(.76,.76,0.))
 rgb/=np.maximum(1.,np.sum(rgb,axis=-1,keepdims=True))
 band=dry&(t<.22)&(d>.42)
 mid=dry&(d<.4)
 assert mid.any() or dry.any()
 def mix(who):return np.round(rgb[who].mean(0),4).tolist()if who.any()else None
 stats=dict(id=sectors[k],centro=[float(v)for v in meseta(k)[:2]],lado=meseta(k)[2],paso=st,esquina=list(tilepos(k)),capa=name,sha_capa=h,vecinos=sorted(reach(*meseta(k)[:2],meseta(k)[2]/2)),seca_m2=round(float(dry.sum()*st*st),2),junta=mix(band),ribera=mix(mid),sumergido=mix(wet&(d<-.5)),n_junta=int(band.sum()))
 return np.rint(rgb*255).astype('u1'),stats
def uv1(k,q):
 x,z,width=meseta(k)
 s=(q-[x,z])/[width,-width]+.5
 assert s.min()>.025 and s.max()<.975,k
 return (np.array(tilepos(k))+s*N)/dim
def write_assets(root):
 f=root/'project'/mask
 pm=root/'project'/mat
 atlas=np.zeros((dim,dim,3),'u1')
 stats={}
 for k in sectors:
  x,z=tilepos(k)
  patch,info=field(k)
  atlas[z:z+N,x:x+N]=patch
  print(k,info['junta'],info['ribera'],info['sumergido'],flush=True)
  stats[k]=info
 # Los canales de la máscara son pesos numéricos de los tres sustratos adicionales.
 bf=io.BytesIO();Image.fromarray(atlas).save(bf,format='PNG')
 png=put(root/'pesos'/Path(mask).with_suffix('.png').name,bf.getvalue())
 f.parent.mkdir(exist_ok=True,parents=True)
 exe=cc.BINARIZE.parents[1]/'ImageToPAA/ImageToPAA.exe'
 assert sha(exe)=='0b786037fc708931bcc85088ba69648bcf57463bcf3b1d3a21a35f29b9c2344a'
 if not f.exists():
  cp=sp.run([str(exe),str(png),str(f)],capture_output=True,timeout=60,creationflags=sp.CREATE_NO_WINDOW,cwd=root)
  assert cp.returncode==0 and f.is_file()and f.stat().st_size>0
 dec=textura(f.read_bytes())[:,:,:3]
 diff=abs(dec.astype(float)-atlas)/255.
 assert dec.shape==atlas.shape and diff.mean()<.025 and np.percentile(diff,99)<.134
 # Reutilizar la configuración Multi del proyecto y sus referencias instaladas.
 rv=data(oldmat);assert code(rv)==sha(V/oldmat)=='91ef8ade7a6a3f90feb41857d3c6ec298a347c07ac26319e010170d319480599'
 rv=rv.decode('ascii')
 assert rv.count('0.85,0.96,0.84,1')==2 and rv.count('grava13_mask')==1
 rv=rv.replace('0.85,0.96,0.84,1','0.704,0.772,0.686,1').replace('0.015,0.019,0.014','0.006,0.008,0.006').replace('grava13_mask',tag+'_mask')
 paths=re.findall(r'texture="(dz\\[^"]+)"',rv)
 assert len(paths)==8 and mask.replace('/','\\') in rv
 refs={s:sha(V/s)for s in paths}
 put(pm,rv.encode('ascii'))
 note=dict(mapa=A['mapa'],mundo=read(root/'mundo.json')['despues'],terreno=A['archivos']['narva_trial.pbo'],original=code(data(oldmat)),rvmat=sha(pm),mascara=sha(f),producto=sha(png),herramienta=sha(exe),tamano=dim,bloque=N,recursos=refs,regiones=stats,error_medio=float(diff.mean()),p99=float(np.percentile(diff,99)))
 save(root/'mezcla.json',note)
 print('atlas',f.stat().st_size,note['mascara'][:10],round(note['p99'],4))
if __name__=='__main__':aplicar();write_assets(D/sys.argv[1])
