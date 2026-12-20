from identidad import *
def vuelta(x=3157.,z=8790.4,r=11.4,r0=8.5,base=3180.):
 a=np.linspace(0,np.pi/2,80)
 assert x+r<base-r0
 return sh.LineString(np.vstack([[[base,8767.]],np.stack([base-r0+r0*np.cos(a),z-r0+r0*np.sin(a)],1),np.stack([x+r-r*np.sin(a),z+r-r*np.cos(a)],1),[x,8819.]]))
def giro(l):
 p=lineal(l,.16)
 u=np.gradient(p,axis=0);u=u/norm(u)[:,None]
 v=u[:,::-1]*[1,-1]
 return p,u,v
def barrido(l,w=2.65,d1=5.1,d2=2.4):
 p,u,v=giro(l)
 a,b=p+d1*u,p-d2*u;desp=v*w*.5
 # Proteger también el intervalo entre posiciones. El dibujo se redondea una vez,
 # antes de calcular los márgenes que se mostrarán al modelar.
 h=np.stack([a+desp,a-desp,b-desp,b+desp],axis=1)
 puentes=sh.convex_hull(sh.multipoints(np.concatenate([h[:-1],h[1:]],axis=1)))
 q=sh.union_all(puentes).buffer(.034).simplify(.009)
 return sh.Polygon(np.round(sh.get_coordinates(q.exterior),5))

def comprobar_curvas(q):
 # Referencia de dos cuartos de círculo exactos. La derivada es analítica.
 t=np.linspace(0,np.pi/2,3600);s=np.sin(t);c=np.cos(t)
 arcos=[(np.c_[3171.5+8.5*c,8781.7+8.5*s],np.c_[-s,c]),
        (np.c_[3169.95-12.65*s,8802.85-12.65*c],np.c_[-c,s])]
 esquinas=[]
 for d in (-2.4,5.1):
  for w in (-1.325,1.325):
   camino=np.vstack([[3180.+w,8767.+d],*[a+d*u+w*u[:,::-1]*[1,-1]for a,u in arcos],[3157.3+w,8819.+d]])
   esquinas.append(sh.LineString(camino))
 lleno=sh.MultiLineString(esquinas)
 assert q.is_valid and not q.interiors and q.contains(lleno)
 borde=q.boundary.distance(lleno)
 # A esta resolución la flecha de cualquier esquina entre muestras es < 1 micrómetro.
 assert borde>.001 and q.contains(sh.Point(3157.3,8819.))
 return borde

def paso_carga(h):
 l=vuelta(3157.3,8790.2,12.65,8.5)
 q=barrido(l);p,_,_=giro(l);borde=comprobar_curvas(q)
 cruce=[sh.get_coordinates(l.intersection(sh.LineString([[3148,z],[3166,z]])))[0]for z in [8792.,8794.5]]
 y=coords(h,p)
 ob,co,ix,es,sc,rad=finales('U')
 proximos=sh.distance(sh.points(xz(co)),q)
 obst=[(q.distance(v.huella),v.ref)for v in traer()if not v.futuro and v.loc=='P']
 columnas=[dict(centro=[x,z],lado=.92)for x in [3151.6,3162.4]for z in [8797.2,8809.9,8822.5]]
 pilares=[rect(j['centro'],0.,j['lado'],j['lado'])for j in columnas]
 hueco=min(q.distance(o)for o in pilares)
 ramas=min(proximos-rad[:,0])
 cerca,ident=min(obst)
 print('paso industrial',ident,round(cerca,3),'vegetación',round(ramas,3),'pilares',round(hueco,3),flush=True)
 assert cerca>.42 and ramas>.42 and hueco>.82
 return dict(estado='Comprobación de espacio en planta. Sin prueba de conducción ni maniobra con remolque.',linea=np.round(sh.get_coordinates(l.simplify(.018)),5),contorno=sh.get_coordinates(q.exterior),entre_posiciones='Envolvente convexa por pares con reserva de 34 mm y simplificación de 9 mm. Control de esquinas por arcos de tangente exacta.',reserva_minima_arco=borde,entrada=cruce,radios=[8.5,12.65],vehiculo=dict(ancho=2.65,largo=7.5,delante_eje=5.1,detras_eje=2.4,paso_de_muestreo=.16),
  soportes_propuestos=columnas,margenes=dict(proximo=ident,piezas=cerca,vegetacion=float(ramas),columnas=float(hueco)),pendiente_maxima_eje=max(abs(np.diff(y)/norm(np.diff(p,axis=0)))))
def entradas(h):
 import pasos as peaton
 li=traer()
 ar=obstaculos()
 d={}
 for loc in 'MBUP':
  q=next(o for o in li if o.loc==loc and o.futuro)
  pub=ref_publica(q)
  raw=propuestas[pub]
  # El modelo aún no existe. Cada salida se calcula desde la prolongación del umbral propuesto,
  # respetando el volumen íntegro reservado y los obstáculos reales exteriores.
  accesos=raw['entradas']
  rutas=[]
  for nom,x,z,x1,z1 in accesos:
   interior=q.rel(x,z);fin=q.rel(x1,z1)
   if nom=='Entrada sureste':continue
   n=un(fin-interior)
   inicio=fin+n*.97
   recta=sh.LineString([fin,inicio+n*.33]).buffer(.61)
   libre=min([v.solido.distance(recta)for v in li if v.loc==loc and v!=q and v.uso!='calle']+[v.distance(recta)for v in ar[loc]])
   assert libre>0.,(nom,libre)
   rutas.append((nom,inicio,n,fin,libre))
  fuentes=[(inicio,n)for nombre,inicio,n,fin,libre in rutas]
  tab,fail=peaton.malla_pie(loc,li,h,ar[loc],.27,reservas={q.ref:fuentes})
  assert not fail,fail
  paths=[w for w in tab if w['id']==q.ref]
  assert len(paths)==len(rutas)
  sal=[]
  for registro,(nom,inicio,n,fin,libre)in zip(paths,rutas,strict=True):
   assert registro['inicio']<.45,(nom,registro['inicio'])
   sal.append(dict(nombre=nom,desde_borde=np.vstack([fin,registro['p']]),largo=sh.LineString([fin,*registro['p']]).length,inicio_libre=libre))
   print(pub,nom,round(libre,2),round(sal[-1]['largo'],1),flush=True)
  d[pub]=sal
 return d
def hacer():
 h,g=firme()
 return dict(carga=paso_carga(h),salidas=entradas(h))
if __name__=='__main__':save(D0/'maniobra.json',hacer())
