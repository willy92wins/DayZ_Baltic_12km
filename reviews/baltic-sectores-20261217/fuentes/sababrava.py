from saba_umbral import *
flecos=world+'/streams/data/sababrava_espuma_ca.paa'
def turbulencia():
 # Azar propio y reproducible en coordenadas del cauce. En esta carta 1 px ≈ 16 mm.
 rng=np.random.default_rng(8159636)
 n=512
 j=np.arange(n)+.5
 x,y=np.meshgrid(j,j)
 s,n0=8.+x/64.,(256.-y)/64.
 d=n0-curva(s)
 def ruidoso(a,b):
  f=ndi.gaussian_filter(rng.normal(size=x.shape),sigma=(a,b),mode='wrap')
  return f/f.std()
 def banda(g,p,q):
  return ndi.map_coordinates(g,[y+p,x+q],order=1,mode='wrap')
 l=ruidoseg=ruidoso(23.,26.)
 b=ruidoso(9.43,18.3)
 u=ruidoso(4.44,7.36)
 z=ruidoso(1.34,2.38)
 ang=9.6*l+3.46*b+.94*u+.49*z
 vec=5.1*ruidoso(11.,13.)+2.18*u+.61*z
 ff=banda(ruidoso(2.07,24.),ang,vec)
 gh=banda(ruidoso(.69,6.6),ang,vec)
 r=banda(ruidoso(5.5,10.),ang,vec)
 r1=banda(ruidoso(1.,1.4),ang,vec)
 cel=banda(ruidoso(2.87,3.3),ang,vec)
 sal=.52*ruidoso(.48,.52)+.25*r1+.21*ruidoseg+.28*r
 u0=chorro(s,d)+.25*l+.087*b+.034*z
 cresta=np.exp(-np.square((u0-12.14)/.89))
 caida=np.exp(-np.square((u0-11.4)/.58))
 cola=np.exp(-np.square((u0-12.88)/.85))
 mojada=(1.-mix(abs(d)+.07*b,1.43,2.21))*mix(s,8.52,9.37)*(1.-mix(s,14.4,15.46))
 bandas=mix(.82*ff+.57*gh+.67*r+.28*r1,-.38,1.68)
 burbujas=mix(.58*sal+.25*r1+.4*r+.23*gh+.12*ff,-.46,.92)
 lineas=(1.-mix(abs(cel-.42*b),.037,.42))*(.46+.47*mix(sal,-.41,.63))
 volumen=np.clip(.39*caida+1.23*cresta+.73*cola,0.,1.08)
 peso=.84*bandas+.27*lineas+.14*burbujas
 polvo=np.clip(.42*bandas+.7*burbujas+.48*lineas,.0,1.29)
 res=mojada*volumen*(peso*(1.-.84*cola)+polvo*(.84*cola))
 res*=.81+.22*mix(l+.33*z,-.45,.75)
 a=np.clip(mix(res,.046,1.24)*.87,0.,.92)
 color=np.clip(.9-.071*np.tanh(sal)+.066*a+.041*np.sin(s*.42+z*.63),.75,1.)
 rgb=color[:,:,None]*[226,242,248]
 return np.uint8(np.rint(np.dstack([rgb,a*255.])))
def nueva_paa(root,px=None):
 if px is None:px=turbulencia()
 assert px.shape==(512,512,4) and px.dtype==np.uint8
 buf=io.BytesIO();Image.fromarray(px).save(buf,format='PNG');png=put(root/'pesos'/Path(flecos).with_suffix('.png').name,buf.getvalue())
 f=root/'project'/flecos;f.parent.mkdir(exist_ok=True,parents=True)
 exe=ff.cc.BINARIZE.parents[1]/'ImageToPAA/ImageToPAA.exe'
 assert sha(exe)=='0b786037fc708931bcc85088ba69648bcf57463bcf3b1d3a21a35f29b9c2344a'
 if not f.exists():
  cp=sp.run([str(exe),str(png),str(f)],capture_output=True,timeout=60,creationflags=sp.CREATE_NO_WINDOW,cwd=root)
  assert cp.returncode==0 and f.is_file()and f.stat().st_size>0
 data=f.read_bytes();kind=int.from_bytes(data[:2],'little')
 ofs=struct.unpack_from('<I',data,data.index(b'GGATSFFO')+12)[0]
 wh=struct.unpack_from('<HH',data,ofs);n=int.from_bytes(data[ofs+4:ofs+7],'little');d=data[ofs+7:ofs+7+n]
 assert wh in [(512,512),(32768+512,512)]and kind==0xff05
 if wh[0]>512:d=lzokay.decompress(d,512*512)
 im=np.array(dds(d,512,512,kind));a=im[:,:,3]
 err=np.abs(px[:,:,3].astype(float)-a)
 assert a.min()==0 and a.max()>176 and err.mean()<2.5
 assert not np.max(a[:16])and not np.max(a[-16:]) and not np.max(a[:,:16]) and not np.max(a[:,-16:])
 registro=dict(paa=sha(f),fuente=sha(png),ruta=flecos,bytes=len(data),error_alfa_8b=err.mean(),p95=np.percentile(err,95),equivalente_m2=a.sum()/255./4096.,opaco_50_m2=(a>127).sum()/4096.)
 bg=np.array([86.,110.,135.])
 im1=bg+(im[:,:,:3]-bg)*(a[:,:,None]/255.)
 bf=io.BytesIO();Image.fromarray(np.uint8(im1)).save(bf,format='PNG');put(root/'pesos/detalle.png',bf.getvalue())
 print(registro,flush=True)
 return registro
if __name__=='__main__':nueva_paa(D/sys.argv[1])
