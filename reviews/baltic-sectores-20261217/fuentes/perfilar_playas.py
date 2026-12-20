from litoral import *
def grupo_zona():
 y,g,wet,land,dc,level=cerca_lago()
 # Una franja continua de lago o mar abierto. Las ensenadas estrechas y embocaduras de ríos se excluyen.
 abierto=(-dc>=36)
 lim=np.zeros_like(g)
 ideal=np.array([0.,.75,1.425,2.65,2.125],float)
 envol=ideal[land];lim=land.copy();pur=abs(level-envol)<.001
 err=(wet&((abs(y-envol)>.001)|(g==0)))|((~wet)&(h<envol+.035)&(envol>y+.05))
 err=ndi.maximum_filter(err,3)
 # No variar el nivel ni los apoyos de vía. La malla de costa y las desembocaduras no se mezclan.
 posible=(abs(dc)<32)&(ndi.distance_transform_edt(~abierto)<12.8)&pur&~err
 guard=rv|hum|campo['navegable']|campo['apoyos']|campo['firme']|campo['tren']
 guard|=(vial<18)|(tren<18)
 guard|=(abs(dc)>30)&(dc<0)
 guard|=(np.minimum(np.arange(2048),np.arange(2048)[::-1])<2)[:,None]
 guard|=(np.minimum(np.arange(2048),np.arange(2048)[::-1])<2)[None,:]
 # Pies ya revisados en cauces. Proteger tanto al jugador como el punto de mira y todo su entorno.
 for a in read(M/'fuentes/camaras.json').values():
  for k in ['feet','target']:
   if k not in a:continue
   x,_,z=a[k];i,j=celda(np.float64(x),np.float64(z));guard[max(0,i-10):i+11,max(0,j-10):j+11]=True
 guarda=ndi.maximum_filter(guard,3)
 # Bloquear toda celda junto a caras de agua interior (incluidas las piezas retocadas) que no sean de estos cuatro niveles.
 sel=(posible&~guarda)
 a1=hidrografia()
 idx=np.flatnonzero(sel);q=nodos(idx);u,v=a1.tree.query(sh.points(q),predicate='dwithin',distance=9.)
 malo=(np.max(np.abs(a1.t[v,:,1]-envol.ravel()[idx[u]][:,None]),1)>.001)
 sel.ravel()[idx[u[malo]]]=False
 return sel,dc,land,envol,wet,guarda
def linea(H,level,mask):
 # Intersección de las dos caras de la celda WRP con el plano de agua.
 z=H-level;node=np.arange(2048*2048).reshape(H.shape)
 dx=np.int64([0,1,2049,2048]);k=node[:-1,:-1][ndi.maximum_filter(mask,3)[:-1,:-1]]
 arr=k[:,None]+dx;part=z.ravel()[arr]
 ok=(part.min(1)<=0)&(part.max(1)>0)
 tr=np.vstack([arr[ok,:3],arr[ok][:,[0,3,2]]])
 points=z.ravel()[tr]
 tr=tr[(points.min(1)<=0)&(points.max(1)>0)]
 Z=z.ravel()[tr];x=np.roll(Z,-1,axis=1)
 i,j=np.where((Z<=0)!=(x<=0));a=tr[i,j];b=tr[i,(j+1)%3]
 s=Z[i,j]/(Z[i,j]-x[i,j]);p=nodos(a)*(1-s[:,None])+nodos(b)*s[:,None]
 g=p.reshape(-1,2,2)
 seg=g[leng(g[:,0]-g[:,1])>1.e-6]
 if not len(seg):return [],0.
 lines=sh.get_parts(sh.line_merge(sh.multilinestrings(sh.linestrings(np.round(seg,5)))))
 return [sh.get_coordinates(l)for l in lines],float(np.sum(leng(seg[:,1]-seg[:,0])))
def medir(H,level,franja,sel):
 lines,km=linea(H,level,franja)
 delta=[];puntos=[]
 for path in lines:
  l=cum(path)
  if l[-1]<18:continue
  t=equi(path,.75);u=t[9:-9]
  a=unit(u-t[:-18]);b=unit(t[18:]-u)
  idx=sel[celda(*u.T)]
  delta.extend(np.rad2deg(np.arccos(np.clip(np.sum(a*b,1),-1,1)))[idx])
  puntos.extend(u[idx])
 ang=np.array(delta);puntos=np.asarray(puntos)
 picos=[]
 for i in np.argsort(ang)[::-1]:
  if not picos or min(leng(puntos[i]-np.asarray(q[0]))for q in picos)>80:
   picos.append([puntos[i].round(1),float(ang[i])])
  if len(picos)>=9:break
 return dict(m=km,angulos=np.percentile(ang,[50,75,90,95,99,100]),mas30=int((ang>30).sum()),muestras=len(ang),lugares=picos)
def ajustar():
 sel,dc,land,nivel,wet,guarda=grupo_zona()
 antes=np.load(C/'hd.npy')
 # Usar el perfil original filtrado como plano local y suavizar las variaciones de la normal. La profundidad del fondo y las referencias de pleamar se conservan.
 piso=h.astype(float)
 A=piso-nivel
 B=ndi.gaussian_filter(piso,.93)-nivel
 C0=ndi.gaussian_filter(piso,1.6)-nivel
 U=ndi.gaussian_filter(A,.63)
 yy=ndi.gaussian_filter(np.maximum(piso-nivel,0.),2.7)
 dist_tierra=ndi.distance_transform_edt(sel)
 peso=np.minimum(1.,dist_tierra/2.75)*np.clip((27.-abs(dc))/12,0,1)
 base=.70*B+.30*C0
 target=piso+np.clip(base-A,-.40,.31)*peso
 # Al conservar signos en todos los vértices no se crea ni se corta un brazo, ni desaparece una isla.
 target=np.where(piso<nivel,np.minimum(target,np.maximum(piso,nivel-.036)),np.maximum(target,np.minimum(piso,nivel+.036)))
 mar=land==1
 for z in [.51,1.0]:
  filtrado=np.where(piso<z,np.minimum(target,np.maximum(piso,z-.01)),np.maximum(target,np.minimum(piso,z+.01)))
  target=np.where(mar,filtrado,target)
 target=np.where(~mar&(piso<=1.004),piso,target)
 # Mantener el lecho útil bajo el agua. Los puntos en tierra seca se pueden redondear sin modificar niveles de agua.
 target=np.where((dc<0)&(piso<nivel-.45),np.minimum(target,piso),target)
 target=np.where((dc>0)&(piso<nivel+.01)&(nivel>1.2),piso,target)
 target=np.where((dc<0)&(target<1.)&~mar,piso,target)
 target=np.where((dc<0)&(piso<-.05),piso,target)
 ok=sel&(abs(target-piso)>.003)&(antes==h)
 post=antes.copy();post[ok]=target[ok]
 assert np.all((post[ok]<nivel[ok])==(h[ok]<nivel[ok])) and not guarda[ok].any()
 assert np.all(h[ok&~mar]>=1.004)
 informe=[]
 for i,nombre,cota in [(1,'Golfo',.75),(2,'Ládoga',1.425),(3,'Peipus',2.65),(4,'Ilmen',2.125)]:
  sector0=sel&(land==i)
  zonas=ok&sector0
  puntos=np.abs((post-h)[zonas])
  r=medir(h,cota,sector0,zonas);t=medir(post,cota,sector0,zonas)
  print(nombre,'nodos',len(puntos),'despl.',np.percentile(puntos,[50,99,100]).round(3),'metros',int(r['m']),int(t['m']),'ang',r['angulos'].round(1),t['angulos'].round(1),'agudos',r['mas30'],t['mas30'],flush=True)
  informe.append(dict(nombre=nombre,cota=cota,antes=r,ahora=t,nodos=len(puntos),zmax=puntos.max()))
 np.save(C/'he.npy',post)
 np.savez_compressed(C/'zonacosta.npz',sel=sel,dc=dc.astype('f'),zona=land,agua=nivel.astype('f'))
 (D/'playas.json').write_bytes(enc(informe))
def zonas():
 sel,dc,land,nivel,wet,guard=grupo_zona()
 np.savez_compressed(C/'zonacosta.npz',sel=sel,dc=dc.astype('f'),zona=land,agua=nivel.astype('f'))
if __name__=='__main__':zonas()
