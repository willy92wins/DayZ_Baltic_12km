from pliussa_alto import Vuelta,patron
from aluvion import *
from respaldo_temporal import real
def imagen(root,n,im):
 p=io.BytesIO();Image.fromarray(im).save(p,format='PNG');nombre=put(root/'pesos'/Path(n).with_suffix('.png').name,p.getvalue())
 exe=ff.cc.BINARIZE.parents[1]/'ImageToPAA/ImageToPAA.exe'
 assert sha(exe)=='0b786037fc708931bcc85088ba69648bcf57463bcf3b1d3a21a35f29b9c2344a'
 destino=root/'project'/n;destino.parent.mkdir(parents=True,exist_ok=True)
 if not destino.exists():
  cp=sp.run([str(exe),str(nombre),str(destino)],capture_output=True,timeout=60,creationflags=sp.CREATE_NO_WINDOW,cwd=root)
  assert cp.returncode==0 and destino.is_file()and destino.stat().st_size>0
 dec=pixeles(destino.read_bytes())[:,:,:im.shape[2]]
 err=abs(im.astype(float)-dec);assert dec.shape==im.shape and err.mean()<7.5
 return dict(paa=sha(destino),fuente=sha(nombre),convertidor=sha(exe),error_medio=err.mean(),p95=np.percentile(err,95)),dec
def suelo_local(xx,zz):
 area=real/'piel9';f=area/'m0.dxt'
 assert sha(f)==read(area/'areas.json')['sha']['m0.dxt']
 mat=np.memmap(f,'B','r',shape=(3072,3072,16))
 cells=np.zeros((*xx.shape,3),'f')
 for j in np.unique((12288-zz).astype(int)//384):
  for i in np.unique(xx.astype(int)//384):
   roi=(((12288-zz)//384)==j)&((xx//384)==i)
   b=np.array(dds(mat[96*j:96*(j+1),96*i:96*(i+1)].tobytes(),384,384,0xff05))
   cells[roi]=b[np.floor(12288-zz[roi]).astype(int)%384,np.floor(xx[roi]).astype(int)%384,:3]/255.
 return cells
def preparar():
 o=Vuelta();root=D/'p_alto';n=512;w=o.escala_uv
 t=np.load(root/'altura_prueba.npy');src=np.load(root/'Pliussa-fuente.npz')
 cx,cz=centro(o)
 xx,zz=np.meshgrid(cx+(np.arange(n)+.5-.5*n)*(w/n),cz-(np.arange(n)+.5-.5*n)*(w/n))
 q=np.c_[xx.ravel(),zz.ravel()]
 def medir(tris):
  pl=Plano(tris)
  return np.hstack([pl.top(b)for b in np.array_split(q,11)]).reshape(xx.shape)
 g=suelo(q,t).reshape(xx.shape);r=medir(src['r']);v=medir(src['v'])
 seco=ndi.distance_transform_edt(np.maximum(g,r)>=v)*w/n
 dif=r-g;borde=ndi.distance_transform_edt(dif>=0.)*w/n
 bosque,prado,espiga=ndi.gaussian_filter(suelo_local(xx,zz),(1.54,1.54,0.)).transpose(2,0,1)
 rng=np.random.default_rng(128637)
 def grano(l):
  a=ndi.gaussian_filter(rng.normal(size=xx.shape),l*n/w)
  return a/a.std()
 a=grano(1.87);b=grano(.68);c=grano(.26);d=grano(.075)
 gr=.41*a+.29*b+.18*c+.12*d
 exterior=np.maximum(1.-mix(borde+.21*gr,.21,1.92),1.-mix(dif,.025,.27))
 seca=mix(seco+.15*gr,.19,1.53)
 claro=mix(.56*a+.28*c-.22*b+.34*d,-.61,1.14)
 # Concentrar grava en la cara húmeda. Dejar manchas vegetales irregulares en los lados más planos.
 granos=np.maximum(0.,1.-bosque-prado-espiga)
 guia=np.stack([(.135+.22*claro)*granos,bosque+.066*claro,.88*(prado+espiga)+.03*claro],-1)
 base=np.stack([.135+.28*claro,.04+.115*(1.-claro),.036+.095*claro],-1)
 agua=np.stack([.66+.23*claro,.013+.012*claro,.04+.015*claro],-1)
 factor=np.clip(.22+.76*exterior+.066*gr,0.,.98)
 crom=guia*factor[:,:,None]+(1.-factor[:,:,None])*base
 crom=seca[:,:,None]*crom+(1.-seca[:,:,None])*agua
 crom=ndi.gaussian_filter(np.maximum(0.,crom),(.56,.56,0.));crom/=np.maximum(1.,crom.sum(-1,keepdims=True))
 ruta=world+'/streams/data/'+tinte(o)
 mm=ruta+'_mask.paa';mt=ruta+'.rvmat';mc=ruta+'_mc.paa'
 m0,post=imagen(root,mm,np.uint8(np.rint(crom*255.)))
 # Compactar la humedad en la parte seca exterior, sin opacar el agua ni pintar una raya horizontal.
 activo=mix(dif,-.29,-.094)*mix(seco,.42,1.23)
 alpha=(.23+.085*claro+.093*exterior)*activo*(1.+.156*gr+.116*d)
 alpha=ndi.gaussian_filter(np.clip(alpha,0.,.51),.52);alpha[seco<.3]=0.
 rgb=[43.,48.,54.]+np.zeros((*xx.shape,3))
 peso=mix(bosque+.035*gr,.28,.84)[:,:,None]
 rgb=rgb*(1.-peso)+peso*[31.,29.,25.]
 rgb*=1.+.133*gr[:,:,None]+.12*d[:,:,None]
 m1,dec=imagen(root,mc,np.uint8(np.rint(np.dstack((rgb,alpha*255.))).clip(0,255)))
 assert int(dec[seco==0.,3].max())<8
 base=D/'cauces7';nombre=world+'/streams/data/surpaso14.rvmat'
 origen=(base/'project'/nombre).read_bytes()
 assert code(origen)==read(base/'texturas.json')['archivos'][nombre]and origen.count(b'surpaso14')==2
 arch=put(root/'project'/mt,origen.replace(b'surpaso14',b'pliussa_alto'))
 x=dict(archivos={mt:sha(arch),mc:m1['paa'],mm:m0['paa']},mascara=m0,macro=m1,lado=w,centro=centro(o),agua=int(dec[seco==0.,3].max()))
 save(root/'texturas.json',x);print('tierra',m0['error_medio'],'color',m1['error_medio'],x['agua'],flush=True)
def equilibrar(root):
 # Corrección local calibrada en V27 a partir de las dos tomas I y J. Sólo se sustituye el PAA macro.
 base=D/'cauces7';o=Curso(s14);n=512;w=96.;cx,cz=centro(o)
 nominal=world+'/streams/data/surpaso14_mc.paa'
 art=(base/'project'/nominal).read_bytes();assert code(art)==read(base/'texturas.json')['archivos'][nominal]
 tex=pixeles(art)
 png=np.asarray(Image.open(base/'pesos/surpaso14_mc.png'))
 xx,zz=np.meshgrid(cx+(np.arange(n)+.5-.5*n)*(w/n),cz-(np.arange(n)+.5-.5*n)*(w/n))
 y=png.astype(float);p=y[:,:,:3]
 # Punto de transición entre hojarasca y árido. Desaturar y absorber la sobreexposición o el oscurecimiento en cada cara.
 rng=np.random.default_rng(81289);variacion=.52*rng.normal(size=xx.shape)+ndi.gaussian_filter(rng.normal(size=xx.shape),1.2)
 sombra=1.-mix(np.hypot((xx-5906.55)/2.69,(zz-1492.35)/2.72),.46,1.22)
 izquierda=1.-mix(np.hypot((xx-5913.34)/2.39,(zz-1492.4)/6.2),.48,1.37)
 claro=1.-mix(np.hypot((xx-5907.9)/3.18,(zz-1485.41)/4.21),.55,1.52)
 zona=np.maximum.reduce([izquierda,sombra,claro])
 nvo=np.zeros_like(p)+[46.,52.,60.]
 nvo+=claro[:,:,None]*[3.,5.,8.]+izquierda[:,:,None]*[-7.,-4.,-2.]+sombra[:,:,None]*[-3.,0.,3.]
 nvo*=1.+.115*variacion[:,:,None]
 p[:]=(1.-zona[:,:,None])*p+zona[:,:,None]*nvo
 y[:,:,3]*=(1.-.12*zona)
 incluir=(y[:,:,3]>0.)
 x,post=imagen(root,nominal,np.uint8(np.rint(np.clip(y,0,255))))
 assert post.shape==tex.shape and np.max(post[tex[:,:,3]==0,3])<10
 print('V27',np.sum(np.any(tex!=post,2)&incluir)*w*w/n/n,x['paa'],flush=True)
 save(root/'matiz.json',dict(ruta=nominal,antes=code(art),despues=x['paa'],detalle=x))
