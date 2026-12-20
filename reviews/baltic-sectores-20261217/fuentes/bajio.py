from estuario import *
def trasera(t,r):
 # Un triángulo en sombra, entre la piedra y el abeto, dejaba ver la espuma de tierra.
 # Subdividir sólo los seis radios del punto deficiente. Cada par de aristas vecinas
 # comparte el mismo punto medio, sin cambios en el perímetro de la pieza.
 a=np.array([4787.,5385.]);cerca=leng(r[:,:,::2]-a)<.00001
 assert cerca.sum()==6 and cerca.sum(1).max()==1
 tris=r[cerca.any(1)]
 u,v,w=np.stack([np.roll(tr,-np.argmax(hit),axis=0)for tr,hit in zip(tris,cerca[cerca.any(1)])],axis=1)
 def alza(pts,dh):
  p=pts.copy()
  p[:,1]=np.maximum(p[:,1],suelo(p[:,::2],t)+dh)
  return p
 b=alza((u+v)/2,.041);c=alza((u+w)/2,.041)
 h=alza(u,.058)
 tri=lambda x,y,z:np.stack([x,y,z],axis=1)
 f=np.vstack([r[~cerca.any(1)],tri(h,b,c),tri(b,v,w),tri(b,w,c)])
 assert len(f)==len(r)+12
 # A la derecha del abedul, cubrir el pequeño hueco sin variar el asiento bajo el tronco.
 centro=np.array([4798.5,5387.5])
 mitad=.5*(f+np.roll(f,-1,1))
 arista=leng(mitad[:,:,::2]-centro)<.00001
 assert arista.sum()==2
 x,y,z=np.stack([np.roll(tr,-np.argmax(hit),axis=0)for tr,hit in zip(f[arista.any(1)],arista[arista.any(1)])],axis=1)
 ini=(x+y)/2
 p=alza(ini,.052)
 assert (p[:,1]>ini[:,1]).all()
 return np.vstack([f[~arista.any(1)],tri(x,p,z),tri(p,y,z)])
def rocío():
 # Filamentos oblicuos de baja saturación en el reflujo. Alpha cero antes de la primera hilera.
 img=hebras().astype(float)
 x=np.arange(512)+.5;u,v=np.meshgrid(x,x)
 s=8.+u/64.;n=(256.-v)/64.;d=n-sd.curva(s);j=sd.chorro(s,d)
 rng=np.random.default_rng(411223)
 def campo(lon,lat):
  a=ndi.gaussian_filter(rng.normal(size=j.shape),(lat,lon),mode='wrap')
  return a/a.std()
 v0=campo(9.,6.);w=campo(4.,3.);f=campo(.91,.8)
 fibras=ndi.map_coordinates(campo(12.,1.61),[v+2.7*v0+1.85*w+.2*f,u+.8*w],order=1,mode='wrap')
 vena=abs(d+1.19+.57*(s-10.59)+.12*v0+.043*w)
 llega=mix(j,9.43,9.67)*(1.-mix(j,10.72,11.86))
 peso=llega*(1.-mix(vena,.23,.79))*(1.-mix(abs(d)+.079*w,1.64,2.25))
 grano=mix(.37*f+.66*w+.52*fibras+.25*v0,-.96,1.1)
 a=img[:,:,3]/255.
 lumin=np.array([140.,165.,167.])*(.942+.088*np.tanh(.6*f+.58*w+.33*v0))[:,:,None]
 capa=np.minimum(.82,peso*(.372+.447*grano))
 prev=a*(1.-capa)
 img[:,:,:3]=np.where((capa>0)[:,:,None],(img[:,:,:3]*prev[:,:,None]+lumin*capa[:,:,None])/np.maximum(prev+capa,1.e-6)[:,:,None],img[:,:,:3])
 img[:,:,3]=np.maximum(a,np.minimum(.884,capa+prev))*255.
 return np.rint(img).clip(0,255).astype('B')
def prueba():
 t,w,r,e,z,rc=sd.serie();f=trasera(t,manto(t,r))
 comprobar(t,r,f,z,rc)
 ver(23,[(x,y)for x,y in [(837,398),(848,397),(869,399),(885,400),(368,598),(1055,427)]],f)
 c=rocío();print('Aire con vetas',c[:,:,3].sum()/4096./255.)
if __name__=='__main__':
 if len(sys.argv)==1:prueba()
 else:montar(D/sys.argv[1],trasera,rocío)
