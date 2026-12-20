"""Plan de vistas desde la altura de un jugador a pie. Altura de pies interpolada en Roadway."""
from acceso_s import *
PLAN=[
(U,'Ust-Luga · Casa azul desde el camino',(-5.65,-13.20),(-.32,1.98,-1.34)),
(U,'Ust-Luga · El banco y el umbral',(3.6,-7.2),(.07,1.36,-3.39)),
(U,'Ust-Luga · Comunicación entre las habitaciones',(3.12,-1.57),(-1.6,1.27,-1.28)),
(U,'Ust-Luga · Salida de servicio al patio',(-8.04,5.86),(-3.53,1.55,1.73)),
(B,'Begunitsy · Casa amarilla y frente a la calle',(16.25,-8.74),(2.53,2.18,.5)),
(B,'Begunitsy · Paso entre la cerca y la entrada',(8.14,.91),(2.96,1.33,1.75)),
(B,'Begunitsy · Recibidor y cocina',(1.83,3.54),(1.39,1.24,-1.57)),
(B,'Begunitsy · Muebles y regreso al zaguán',(-2.01,-2.61),(1.70,1.16,-2.03))]
def toma(c,k,p,at):
 geo,veg=holgura(c,sh.Point(p))
 g=c.o[1]+c.h(p);feet=pies(c,p);h=feet[1];tgt=c.a3(at)
 pts=np.array(sh.Point(p).buffer(.31).exterior.coords)
 desn=float(np.ptp(piso(c,pts)))
 u=np.array([p[0],h+1.6-c.o[1],p[1]])
 d=np.array(at)-u
 def ray(tris):
  e=tris[:,1]-tris[:,0];f=tris[:,2]-tris[:,0]
  r=np.cross(d,f);det=(e*r).sum(1)
  a=u-tris[:,0];s=np.cross(a,e)
  ti=lambda p,q:(p*q).sum(1)/np.where(abs(det)<1e-10,np.nan,det)
  j=ti(a,r);v=ti(s,d);t=ti(s,f)
  ok=(j>=0)&(v>=0)&(j+v<=1)&(t>.002)&(t<1)
  return float(t[ok].min())if ok.any()else 1.
 # La visual propia usa las hojas cerradas, por eso se separa de muebles y terceros.
 propia=ray(c.f.v['V'][c.f.f['V']])
 fijos=min([(ray(c.l3(o.mundo(m,'V'))[o.f['V']]),Path(n).stem)for n,o,m in c.objetos.values()if 'V'in o.v]+[(1.,'')])
 muebles=min([(ray((f.v['V']@r+a)[f.f['V']]),Path(n).stem)for n,f,r,a in c.ref.values()if 'V'in f.v]+[(1.,'')])
 dist=min(geo[0],veg[0])
 print(k,'geometría / verde / desnivel',np.round([geo[0],veg[0],desn],3),geo[1],'vista',round(propia,2),fijos,muebles,flush=True)
 aux=dict(ground=g,local=p,support=h-g,suelo=h,geo=geo[0],edificio=geo[1],vegetacion=veg[0],clear=dist,desnivel=desn,id=k,sector=c.d['localidad'],fraccion=propia,fijos=fijos,muebles=muebles,objetivo=at)
 return feet,tgt,aux
def medir_visita(nativo,strict=True):
 w=cargar_w(nativo);acc=read(T/nativo/'accesos.json');assert acc['mundo']==code(w.buf)
 casas={i:Casa(i,w=w).patio()for i in OBJ}
 filas=[];apoyos=[];vista={i:[]for i in OBJ}
 for num,(uid,leyenda,p,at)in enumerate(PLAN,53):
  k='V%02d'%num;c=casas[uid]
  pies_m,meta,data=toma(c,k,p,at)
  if strict:
   assert data['ground']>1.3 and data['clear']>.395 and data['desnivel']<.10 and -.001<=data['support']<.3
   assert min(data['fijos'][0],data['muebles'][0])>.68 and data['fraccion']>.32
  filas.append([k,leyenda,pies_m,meta]);apoyos.append(data);vista[uid].append((k,p,at[::2]))
 for k,c in casas.items():
  outdata(T/f'concepto/vistas-{k}.svg',dibujar(c,18,[RUTAS[k]],vista[k]))
 if strict:save(T/nativo/'camaras.json',dict(mundo=code(w.buf),fuente=sha(F/'vistas_s.py'),filas=filas,datos=apoyos))
if __name__=='__main__':medir_visita(sys.argv[1],len(sys.argv)==2)
