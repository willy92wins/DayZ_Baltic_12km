from textura import *
from union_nueve import trazado as caminos
def fundir(v,a=0.,b=1.):
 z=np.clip((v-a)/(b-a),0.,1.);return z*z*(3.-2.*z)
def pintar_mascara(lineas,lado):
 y=Image.new('L',(2048,2048));d=ImageDraw.Draw(y)
 for r in lineas:
  xy0=np.rint((np.asarray(r)*[1,-1]+[0,N])/6).astype(int).ravel().tolist()
  d.line(xy0,1,width=lado)
  for x0,y0 in [xy0[:2],xy0[-2:]]:d.ellipse((x0-lado//2,y0-lado//2,x0+lado//2,y0+lado//2),1)
 return np.asarray(y).astype(bool)
def nichos():
 p=C/'rodales2.npz'
 if p.is_file():
  with np.load(p)as n:return {k:n[k]for k in n.files}
 t=terreno_final()
 with np.load(C/'vegetacion.npz')as n:
  ix=n['planta'][n['traslado']];d=n['nuevo'][n['traslado']].astype(float)-n['antes'][n['traslado']].astype(float)
 # Recuentos medidos, no asumir que el color de la ortofoto equivale a una densidad forestal.
 arbolado={}
 for key in ['conifera','frondosa','carrizo','matorral']:
  w=campo[key].copy();j=tipos[ix]==key
  np.add.at(w,celda(*xz[ix[j]].T),-1)
  np.add.at(w,celda(*(xz[ix[j]]+d[j,::2]).T),1)
  assert w.min()>=0 and int(w.sum())==int(np.sum(tipos==key))
  arbolado[key]=ndi.gaussian_filter(w,1.72 if key!='carrizo'else 1.05)
 con=arbolado['conifera'];fr=arbolado['frondosa'];denso0=con+fr
 # Manchas de altura variable. Dos escalas de ruido determinista en espacio del mapa, sin repetir patrones por tesela.
 rng=np.random.default_rng(88877)
 def campo_a(s):
  z=ndi.gaussian_filter(rng.standard_normal(h.shape,dtype='f'),s);return np.clip(z/(z.std()*1.95),-1.,1.)
 macro=campo_a(7.7);ramas=campo_a(1.16)
 with np.load(C/'zonacosta.npz')as y:dc=y['dc'];costa=y['zona'];nivel=y['agua']
 normal=ndi.gaussian_filter(dc,.88)
 with np.load(C/'litoral.npz')as y:alto=y['y']
 mar=(abs(nivel-alto)<.01)&(abs(dc)<45)
 pl=ndi.gaussian_filter(mar.astype('f'),.73)
 # Los ríos y los materiales pintados en el cierre de márgenes se dejan intactos.
 salvo=campo['apoyos']|campo['navegable']|vigente()['respeto']
 for a in read(M/'fuentes/camaras.json').values():
  for k in ['feet','target']:
   if k not in a:continue
   x,_,z=a[k];i,j=celda(np.float64(x),np.float64(z));salvo[max(0,i-4):i+5,max(0,j-4):j+5]=True
 corta=ndi.distance_transform_edt(~salvo).astype('f')*6.
 v=dict(conifera=con,frondosa=fr,arboles=denso0,juncos=arbolado['carrizo'],matorral=arbolado['matorral'],macro=macro,ramas=ramas,
        costa=costa,nivel=nivel.astype('f'),dc=dc,orilla=normal,abierto=pl,pend=np.hypot(*np.gradient(t,6.)),proteccion=corta,
        sendas=pintar_mascara(caminos().values(),5),vias=pintar_mascara(ejes.values(),5),
        agua=ndi.distance_transform_edt(~vigente()['agua'][::3,::3]).astype('f')*6,
        cobertura=ndi.gaussian_filter((musgo[:,:,0]>150).astype('f'),1.8),
        pasto=ndi.gaussian_filter((musgo[:,:,2]>150).astype('f'),2.3))
 np.savez(p,**v);return v
def trayectos():
 cortes={int(i):v for i,v in read(D/'curvas_v3.json')['retirar'].items()}
 grupos=[];etiquetas=[]
 # Las antiguas trazas del humedal que no tienen paso se pierden antes del agua. Las piezas transitables existentes no se mueven.
 for i,p in ejes.items():
  g=equi(p,.48);s=cum(g);factor=np.ones(len(g))
  for x1,x2 in cortes.get(i,[]):
   m=np.minimum(s-x1,x2-s)
   factor=np.minimum(factor,1.-fundir(m,-1.,8. if i not in (49,105)else 17.))
   if x1<=0:factor[s<12]=0.
   if x2>=s[-1]-1:factor[s>s[-1]-12]=0.
  grupos.append(g);etiquetas.append(np.column_stack([factor,np.full(len(g),i),s]))
 antiguas=(cKDTree(np.vstack(grupos)),np.vstack(etiquetas))
 grupos=[];etiquetas=[]
 datos={v['id']:v for v in read(D/'definitivas.json')}
 trazas=caminos()
 for key,e in read(D/'embarque2/obra.json')['objetos'].items():trazas['T_'+key]=np.array([e['inicio'],e['fin']])
 for no,(k,p)in enumerate(trazas.items()):
  g=equi(p,.45);s=cum(g);r=datos.get(k,{})
  clase=r.get('tipo','paso')
  ancho={'desvio':1.23,'senda':.87,'reserva':.73,'monte':.73,'costa':.79,'tablado':.96,'arcén':1.,'paso':1.05}[clase]
  if k.startswith(('E','J')):ancho=1.15
  velo=np.ones(len(g))
  if clase in ('costa','reserva','monte','senda')and not k.startswith(('S13','S14','S15','S16')):
   velo*=.15+.85*fundir(s,0,13.)
  if k in ['S13c','S16c','S16b','S16a']:velo*=.21+.79*fundir(s,0,13.)
  if k in ('S13d','S14b'):
   bb=read(D/'pasosSur.json')[k];f=np.array(bb['tangente']);d=(g-bb['eje'][0])@f
   velo*=1.-fundir(np.minimum(d,bb['largo']-d),.1,2.4)
  grupos.append(g);etiquetas.append(np.column_stack([np.full(len(g),ancho),velo,s,np.full(len(g),no)]))
 return antiguas,(cKDTree(np.vstack(grupos)),np.vstack(etiquetas))
@lru_cache(1)
def ambiente():
 mapa=nichos();ejes0,sendas=trayectos()
 return mapa,ejes0,sendas,terreno_final()
def forma(micro,u,v):
 # Las coordenadas de la retícula son vértices a intervalos de 6 m, z creciente hacia el norte.
 return ndi.map_coordinates(micro,[v,u],order=1,mode='nearest',prefilter=False)
def linea_real(x,z,m,tree,width):
 d=np.full(x.shape,99.,'f');val=np.zeros((*x.shape,tree[1].shape[1]),'f')
 if m.any():
  p=np.stack([x[m],z[m]],1);s,i=tree[0].query(p,distance_upper_bound=width)
  hit=i<len(tree[1]);w=np.flatnonzero(m)[hit]
  d.ravel()[w]=s[hit];val.reshape(-1,val.shape[-1])[w]=tree[1][i[hit]]
 return d,val
def pintar(i,j,M0,S0):
 env,tf,ts,hh=ambiente()
 # El núcleo de 384x384 se calcula una sola vez. Las copias del solape llevarán exactamente los mismos bloques.
 x,z=np.meshgrid(i*384+np.arange(384,dtype='f')+.5,12288-j*384-np.arange(384,dtype='f')-.5)
 a=celda(x,z)
 u=x/6.;v=2047.-z/6.
 def leer(k):return forma(env[k],u,v)
 def co(p):return np.array(p,dtype='f')
 def mx(p):return np.asarray(p,dtype="f")[...,None]
 def tintar(c1,c2,f):return c1+mx(f)*(c2-c1)
 orig=M0[:,:,:3].astype('f')/255.
 sat=S0[:,:,:3].astype('f')
 protector=fundir(leer('proteccion'),5.,21.)
 # Armónicos de baja amplitud rompen la uniformidad de los bordes, sin desplazar el centro transitable.
 grande=leer('macro');bajo=leer('ramas')
 ond=.37*np.sin(x*.697+z*.416+.74*bajo)+.34*np.cos(z*1.382-x*.236)+.29*np.cos(x*1.878+z*1.03)
 moteado=ond*.48+bajo*.52
 dens=leer('arboles');fr=leer('frondosa');cc=leer('conifera')
 abedul=fr/(.065+dens)
 claro=leer('cobertura');alto=leer('pasto');juncos=leer('juncos')
 lindero=4.*claro*(1.-claro)
 # Puente de hojarasca a herbazal. Los claros grandes y las masas continuas se mantienen reconocibles.
 foliar=fundir(dens+.109*bajo+.045*ond+.046*grande,.035,.68)
 hoja=foliar*(.979-.41*abedul)
 prado=fundir(.84*alto+.13+.26*grande+.19*bajo+.11*ond,.18,.85)
 orilla=leer('orilla');dc=env['dc'][a];abierto=leer('abierto')
 z1=grid(x,z);sensible=vigente()['agua'][z1]|vigente()['orillas'][z1]
 humedo=hum[a]
 camino,aux=linea_real(x,z,env['vias'][a],tf,6.7)
 nuevo,meta=linea_real(x,z,env['sendas'][a],ts,4.7)
 # Estimar el primer plano por las caras nativas en vez de redondear a la celda del agua.
 cerca=(abs(dc)<37)&(abierto>.67)
 diferencia=np.full(x.shape,55.,'f')
 if cerca.any():
  pts=np.stack([x[cerca],z[cerca]],1);diferencia[cerca]=suelo(pts,hh)-env['nivel'][a][cerca]
 # Mantener humedad y parcheado de arena cerca de cada masa grande. La orilla del lago tiene más carrizo.
 rasa=fundir(abierto,.69,.97)*fundir(diferencia,-.22,.04)*(1.-fundir(diferencia,.49,1.86))
 suelo_seco=fundir(leer('agua'),2.5,12.)
 plena=fundir(orig.sum(2),.36,.84)
 natural=suelo_seco*plena*(~sensible)
 puntas=fundir(grande+.53*bajo,.31,.89)*fundir(1.-foliar,.61,.89)
 raya=4.*alto*(1.-alto)
 intensidad=np.maximum(.74*lindero,.39*raya)
 intensidad=np.maximum(intensidad,.39*foliar*fundir(abedul,.14,.67))
 intensidad=np.maximum(intensidad,.26*puntas)
 intensidad=np.minimum(1.,intensidad*1.072)*natural*protector
 intensidad*=1.-.61*humedo
 intensidad=np.where(intensidad>.12,intensidad,0.)
 mezcla=np.stack([hoja,(1.-hoja)*(1.-prado),(1.-hoja)*prado],-1)
 meta_m=tintar(orig,mezcla,intensidad)
 # El satélite varía con la cubierta real, el sotobosque y la exposición, con transición continua en los claros.
 hierba=tintar(co([57,60,31]),co([50,55,26]),prado)
 arbol=tintar(co([27,33,17]),co([35,46,22]),abedul)
 bio=tintar(hierba,arbol,foliar)
 bio+=mx(grande)*co([4.3,1.6,.9])+mx(moteado)*co([2.5,2.6,1.5])
 meta_s=tintar(sat,bio,intensidad*.8)
 # Orilla sólo sobre sustrato real, evitando que el verde invada la lámina. Bancos más anchos en entrantes abiertos.
 playa=env['costa'][a]==1
 pendiente=leer('pend')
 cont=np.clip((.65+grande*.26+.25*bajo+.17*ond)*(.97-.46*foliar),.13,.97)
 faja=1.-fundir(orilla+2.6*moteado,2.,12.+6*grande+4*playa)
 cerca_junco=fundir(juncos,.022,.23)
 grava=np.clip(.18+cont*faja+.27*fundir(pendiente,.13,.245)-.48*cerca_junco,.065,.997)
 costero=tintar(mezcla,co([.05,.38,.57]),np.minimum(1.,cerca_junco+.22*humedo))
 costa_m=costero*mx(1.-grava)
 costa_s=tintar(bio,tintar(co([65,57,38]),co([84,78,59]),.67*playa+.15*moteado+.15),grava)
 f=protector*rasa*(1.-.73*humedo)*(1.-fundir(orilla,11.,24.))
 f*=fundir(diferencia,-.008,.16)
 f=np.where(f>.096,f,0.)
 meta_m=tintar(meta_m,costa_m,f)
 meta_s=tintar(meta_s,costa_s,f*.77)
 # La base negra es grava. Eliminar únicamente las huellas duplicadas con el firme y las que terminaban en el agua o un andén.
 antiguo=aux[:,:,0]
 cerca_firme=mascara2()['vial'][z1]
 real_v=fundir(vial[a].astype('f'),1.,12.)
 d=camino+.19*ond+.19*bajo+.11*grande
 e=1.-fundir(d,1.87+grande*.34,3.55+.45*bajo)
 surcos=np.exp(-((d-1.09)/.479)**2)
 hierba_centro=.203*(1.-fundir(d,0.,.71))*fundir(bajo+.39*grande,-.91,.54)
 seco=(~sensible)&(diferencia>.025)
 eje=antiguo*e*(.84+.13*surcos-hierba_centro+.045*ond)*(.51+.49*real_v)
 eje=np.clip(eje,0.,1.)
 malla=(1.-fundir(camino,3.81,5.7))*protector*seco*(1.-.85*cerca_firme)
 malla*=np.where(humedo&(antiguo>.76),.68,1.)
 malla=np.where(malla>.057,malla,0.)
 virgen=mezcla.copy()
 # La densidad en el eje despejado no debe producir secuencias de claros al restaurar la cuneta.
 sel0=np.clip(.65*claro+.35*foliar,0.,1.)
 virgen=tintar(virgen,np.stack([sel0,(1.-sel0)*(.72-.22*bajo),(1.-sel0)*(.28+.22*bajo)],-1),.54)
 grava_m=tintar(virgen,co([.048,.013,0.]),eje)
 grava_s=tintar(bio,co([85.,78.,62.])+mx(moteado)*co([6.,5.,4.]),eje)
 meta_m=tintar(meta_m,grava_m,malla)
 meta_s=tintar(meta_s,grava_s,malla)
 # Sendas. Bordes interrumpidos, núcleo más compacto, desvanecimiento en miradores y accesos a la ribera.
 radio=meta[:,:,0]*(1.+.133*bajo+.089*ond+.07*grande)
 borde=1.-fundir(nuevo,.27*radio,1.76*radio+.18)
 uso=np.clip((.847+.11*bajo+.04*ond)*meta[:,:,1],.0,1.)
 usage=np.where(nuevo<.47*radio,np.maximum(uso,meta[:,:,1]*.865),uso)
 valido=(~sensible)&(diferencia>.028)&(protector>.05)
 ajuste=protector*borde*usage*valido
 ajuste=np.where(ajuste>.063,ajuste,0.)
 seco_color=tintar(co([81.,74.,56.]),co([92.,84.,66.]),fundir(radio,.71,1.36))
 camino_m=tintar(co([.026,.018,.006]),co([.148,.058,.005]),foliar*.66)
 evita=(camino<2.1)&(antiguo>.91)&(ajuste<eje*.86)
 ajuste=np.where(evita,0.,ajuste)
 meta_m=tintar(meta_m,camino_m,ajuste)
 meta_s=tintar(meta_s,seco_color+mx(moteado)*co([6.,6.,4.]),ajuste)
 # Sólo la parte del bajo ya inundable. El ajuste a la cara del terreno no deja hierba verde flotando.
 mojado=(diferencia<.013)&(diferencia>-.58)&(protector>.91)&(abierto>.91)&~humedo&~campo['isla'][a]&~rv[a]
 meta_m[mojado]=0.
 meta_s[mojado]=np.minimum(meta_s[mojado],[44.,42.,31.])
 peso=np.maximum.reduce([intensidad,f,malla,ajuste])
 permiso=(peso>.055)|mojado
 # El bloque satélite puede conservar su variación original a ambos lados de una senda de un metro.
 margen=(nuevo<2.68)&valido&(protector>.6)&(meta[:,:,1]>.11)
 permiso|=margen
 assert not permiso[protector==0].any()
 assert np.all(np.isfinite(meta_s))and np.all(np.isfinite(meta_m))
 meta_m=np.clip(meta_m,0.,1.);meta_m/=np.maximum(1.,meta_m.sum(2,keepdims=True))
 meta_m[~permiso]=orig[~permiso]
 meta_s[~permiso]=sat[~permiso]
 w=permiso.astype('B')+((ajuste>.31)|(malla>.61)).astype('B')*3+mojado.astype('B')*6
 return np.uint8(np.rint(meta_m*255)),np.uint8(np.rint(np.clip(meta_s,0,255))),w,dict(bioma=int((intensidad>.15).sum()),litoral=int((f>.12).sum()),rural=int((malla>.25).sum()),senda=int((ajuste>.22).sum()),bajio=int(mojado.sum()))
