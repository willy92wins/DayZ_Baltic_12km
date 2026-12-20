from pasaje16 import *
# Una vista a pie por oficio y tres contracampos de los pasos más largos.
CAMARAS=[
 (1,'Vruda · Del arcén al pez de vidrio',(-5.41,-8.56),(.22,-.69,1.19)),
 (2,'Moskovski · Reparto de prensa y acceso a la plaza',(-4.42,-4.97),(-.49,-.41,1.23)),
 (3,'Gdov · Patio de pesaje del lago',(-1.85,-3.22),(.47,-.15,.594)),
 (4,'Ust-Luga · Cabos y reparación de boyas',(4.42,-3.21),(-.379,.077,.937)),
 (5,'Mgá · Taller de bicicletas junto a la vía',(-2.31,-6.76),(-.566,-.004,1.206)),
 (6,'Begunitsy · Taquilla y acceso al cine',(-3.78,-7.41),(-1.83,.177,1.166)),
 (7,'Sestroretsk · Las dachas y el portillo',(-1.716,-5.24),(.875,.314,1.026)),
 (8,'Narva-Jõesuu · El puesto de señales desde tierra',(-3.75,6.53),(-.43,-.221,2.088)),
 (9,'Sillamäe · Las dos entradas a los vestidores',(-3.293,-6.677),(.27,-.344,.996)),
 (10,'Tosno · Recogida y reparto del correo',(-1.023,-5.469),(.039,.071,1.22)),
 (11,'Gátchina · Parque de las golondrinas',(4.831,-6.63),(.651,1.332,.842)),
 (12,'Slantsy · Llegada al cambio de turno',(.283,-7.41),(-.378,.037,1.253)),
 (13,'Mshinskoye · La libreta junto al observatorio',(1.72,-3.814),(-.622,.348,.928)),
 (14,'Liubochazhie · Recogida de la resina',(-1.14,-4.166),(.069,.092,.744)),
 (15,'Saba · El tendedero desde la orilla',(-3.766,-3.413),(.223,.451,1.02)),
 (16,'Nóvgorod · El cantero y la cimbra',(2.55,-6.291),(1.034,.387,1.168)),
 (9,'Sillamäe · Bajada de madera al Báltico',(-4.17,4.632),(-.413,-1.647,.776)),
 (15,'Saba · Del lavadero al cauce',(3.42,1.85),(.039,-.202,.864)),
 (6,'Begunitsy · Entrada por el lado del parque',(-6.631,-4.738),(-3.963,.302,1.248))]
def toma(ev,numero,cam):
 i,t,p,b=cam;l=ev.l
 assert i==l.i
 xy=l.w(p);a=(l.w(b[:2]));g=float(l.h(p)+l.xyz[1]);h=float(piso(l,p)+l.xyz[1])
 circulo=np.asarray(sh.Point(p).buffer(.29).exterior.coords)
 desn=float(np.ptp(piso(l,circulo)));ge,veg=ev.distancia(sh.Point(p))
 k='V%02d'%numero
 u=np.array([p[0],h+1.6-l.xyz[1],p[1]])
 d=np.array([b[0],b[2],b[1]])-u
 def ray(tris):
  e=tris[:,1]-tris[:,0];f=tris[:,2]-tris[:,0]
  r=np.cross(d,f);det=(e*r).sum(1)
  a=u-tris[:,0];s=np.cross(a,e)
  ti=lambda p,q:(p*q).sum(1)/np.where(abs(det)<1e-10,np.nan,det)
  j=ti(a,r);v=ti(s,d);t=ti(s,f)
  ok=(j>=0)&(v>=0)&(j+v<=1)&(t>.002)&(t<1)
  return float(t[ok].min())if ok.any()else 1.
 cercana=ray(ev.visual[ev.nuevo]);campo=min(ray(ev.visual[oid])for oid in ev.titulares)
 aux=dict(ground=g,local=p,support=h-g,suelo=h,geo=ge[0],edificio=ge[1],vegetacion=veg[0],clear=min(ge[0],veg[0]),desnivel=desn,id=k,sector=l.key,fraccion=cercana,oficio=campo)
 print(k,' '.join('%.2f'%v for v in (g,h-g,ge[0],veg[0],desn,cercana,campo)),int(ge[1]),int(veg[1]),flush=True)
 return (k,t,[float(xy[0]),h,float(xy[1])],[float(a[0]),float(l.xyz[1]+b[2]),float(a[1])]),aux
def medir(nativo,camaras=CAMARAS,solo=None,strict=True):
 ev=Evaluar(nativo);rows=[];aux=[]
 for k,c in enumerate(camaras,28):
  if solo and 'V%02d'%k not in solo:continue
  ev.cargar(c[0]);f,v=toma(ev,k,c)
  if strict:assert v['ground']>1.36 and v['desnivel']<.148 and v['clear']>.387 and -.001<=v['support']<1.6 and v['fraccion']>.42,f[0]
  rows.append(f);aux.append(v)
 assert 1<=len(rows)<=19 and (not solo or len(rows)==len(solo))
 return rows,aux
if __name__=='__main__':medir(sys.argv[1],strict=False)
