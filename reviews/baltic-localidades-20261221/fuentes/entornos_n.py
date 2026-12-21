"""Entornos del WRP. Solo cotas, huellas simplificadas y alturas de los volúmenes del barrio."""
from control_n import *
from perfiles_n import leer_fichas,VIEJOS,NUEVOS
from paquete_n import cargar_w
from laminas_n import cartas
from functools import lru_cache
import hashlib
R=93.
COLINDA={'pistas':3.36,'caminos':3.,'carreteras':5.78,'principales':7.4,'tren':4.2}
def redon(a):return np.asarray(a,dtype='f8').round(3).tolist()
@lru_cache(maxsize=256)
def limites(n):
 # El volumen de la maqueta es un rectángulo orientado en torno a la pieza. No incluye modelos ni texturas.
 f=forma(n);v=f.v['V']-f.c
 assert len(v) and np.isfinite(v).all()
 # formas20.py, líneas 51 y 63. Contrastar el cambio de centro sobre tres ejes completos.
 ident=np.r_[np.eye(3).ravel(),np.zeros(3)]
 assert np.array_equal(v,f.mundo(ident))
 return v.min(0),v.max(0)
def volumen(n,m):
 a,b=limites(n)
 v=np.array([[x,y,z]for y in (a[1],b[1]) for x in (a[0],b[0]) for z in (a[2],b[2])])
 v=v@m[:9].reshape(3,3)+m[9:]
 pol=sh.minimum_rotated_rectangle(sh.convex_hull(sh.multipoints(v[:,::2])))
 return pol,float(v[:,1].min()),float(v[:,1].max())
def glosa(d,w,ind,edif,doc,caja):
 k,ref,p,y=d['k'],d['ref'],np.array(d['p']),d['cota']
 r=np.array([d['eje_este'],d['eje_fondo']])
 def local(t):return (np.array(t)-p)@r.T
 def emplazar(xz):return np.asarray(xz)@r+p
 def contorno(a):return sh.Point(p).buffer(a,quad_segs=32)
 limites0=contorno(R)
 recinto=sh.Polygon(d['huella']);parcela=sh.Polygon(d['solar'])
 puerta=[]
 if ref in ('GR01','AL01'):
  corredor,=[item for item in read(T/caja/'pasos-exteriores.json')['pasos'] if item['ref']==ref]
  paso=corredor['recorrido']
 else:paso=None
 for n,sol in enumerate(d['soleras']):
  x,h,z=sol['centro']
  v=sol['aproximacion']if not paso else []
  assert abs(elev(emplazar([x,z]))-y-h)<.00001
  puerta.append(dict(pt=redon([x,h,z]),luz=sol['ancho'],eje=redon(v),nombre=sol['nombre']))
 hi=d.get('altura_propuesta',1.45 if ref=='GR01'else 1.55)
 datos=dict(id=ref,nombre=d['ciudad'],titulo=d['nombre'],puesto=redon(d['origen']),eje=r.tolist(),angulo=d['giro'],
  medidas=[d['ancho'],d['fondo'],hi],borde=redon(local(d['solar'])),puerta=puerta,giro=ref=='GR01')
 if paso:datos['paso']=redon(local(paso))
 # Malla en ejes mundiales. El visor la transforma respetando la diagonal SE a NO.
 xs,zs=[(math.floor(pos/6)*6-108)+6*np.arange(38) for pos in p]
 xx,zz=np.meshgrid(xs,zs)
 plano=np.stack([xx,zz],-1)
 h=w.h[2047-zz//6,xx//6]
 assert np.array_equal(elev(plano).astype(h.dtype),h)
 datos['suelo']=dict(inicio=redon([xs[0]-p[0],zs[0]-p[1]]),ancho=len(xs),cot=redon(h.astype('f8').ravel()-y))
 fondo=[];lineas2=[]
 def forma2(g,t):
  if g.is_empty or not g.intersects(limites0):return
  for a in sh.get_parts(g.intersection(limites0).simplify(.08)):
   if a.geom_type=='Polygon':
    fondo.append([t,redon(local(a.exterior.coords)[:-1])]+[redon(local(b.coords)[:-1])for b in a.interiors])
   elif a.geom_type in ('MultiPolygon','GeometryCollection'):forma2(a,t)
 def linea(g,t,an):
  if g.is_empty or not g.intersects(limites0):return
  for o in sh.get_parts(g.intersection(limites0).simplify(.045)):
   if o.geom_type=='LineString':lineas2.append([t,round(float(an),3),redon(local(o.coords))])
 for tip,tree in lineas().items():
  if tip not in COLINDA:continue
  for i in sorted(tree.query(limites0)):linea(tree.geometries[i],tip,COLINDA[tip])
 for x in doc['plazas']:forma2(sh.Polygon(x),'plaza')
 for t in ('calles','pasos'):
  for x in doc[t]:linea(sh.LineString(x['p']),t,x['semiancho']*2)
 forma2(cartas(caja,sh.box(*(p-R),*(p+R)),k),'agua')
 fijas=[];sombras=[];zonas=[];copas=[];verdes=[]
 sel=np.array(sorted(ind.query_ball_point(p,R+35)))
 grupo=w.obj[sel]
 ar=np.isin(grupo['model'],list(ca.GR))
 raices,tallas,radios,tipos=datos_plantas(grupo[ar])
 for pie,talla,radio,tipo,ob in zip(raices,tallas,radios,tipos,grupo[ar],strict=True):
  if norm(pie[::2]-p)>R:continue
  ix=int(ob['model']);md=ca.GR[ix];uid=int(ob['ids'])
  x0,z0=local(pie[::2]);altura=float(md['maxP'][1]*talla)
  rp=sh.Point(pie[::2]);dist=recinto.distance(rp);h0=pie[1]-y
  if tipo=='tronco':continue
  if h0<hi+.5:verdes.append((dist-radio[0],uid,dist,radio[0],tipo))
  if tipo in ('frondosa','conifera') and h0+.30*altura<hi+.5:copas.append((dist-radio[2],uid,dist,radio[2],tipo))
  if altura<.68 or radio[2]<.15:continue
  sombras.append([*redon([x0,h0,z0,radio[2],altura,radio[0]]),int(tipo=='conifera'),int(tipo not in ('frondosa','conifera'))])
 for ob in grupo[~ar]:
  n=w.n[ob['model']];tipo=categoria(n);m=ob['matrix'].astype(float);uid=int(ob['ids'])
  if tipo in ('ribera','calzada','ferro'):continue
  if norm(m[9::2]-p)>R+9:continue
  poly,lo,top=volumen(n,m)
  if poly.area<.002 or not limites0.intersects(poly):continue
  if top>y and lo<y+hi:
   dst=recinto.distance(poly)
   if dst<4.5:
    f=forma(n)
    envol=sh.convex_hull(sh.multipoints(np.vstack([f.mundo(m,b)[:,::2]for b in ('V','G')if b in f.v])))
    dst=recinto.distance(envol)
    assert dst>0.,(ref,n,uid)
   zonas.append((dst,uid))
  if top-y<-.6 or top-lo<.25 or poly.area<.14:continue
  vv=local(sh.get_coordinates(poly)[:-1])
  assert vv.shape==(4,2)
  fijas.append([redon(vv),round(lo-y,2),round(top-y,2),int(uid in edif)])
 def registro(t):
  if not t:return None
  return [round(float(min(t)[0]),3),int(min(t)[1])]
 datos.update(fondo=fondo,rutas=lineas2,plantas=sombras,vecinos=fijas,mas_proximo=registro(zonas),tronco=registro(verdes),copa=registro(copas))
 assert len(datos['puerta'])==2 and all(u is None or u[0]>.0 for u in (datos['mas_proximo'],datos['tronco'],datos['copa']))
 print(ref,'masas',len(fijas),'vegetación',len(sombras),'márgenes',*[datos[m]for m in ('mas_proximo','tronco','copa')],flush=True)
 return datos
def reunir(caja,lista):
 f=T/caja;w=cargar_w(caja);wr=read(f/'wrp.json')
 assert code(w.buf)==wr['wrp']and code(w.h.tobytes())==wr['alturas']
 utilizar(w.h)
 viejas=FZ.parent/'evidencia'
 sols=leer_fichas();orden=[*NUEVOS,*VIEJOS]
 urbanas=read(f/'urbanizacion.json')|read(viejas/'urbanizacion.json')
 edi={d['id']for g in (read(f/'registro.json'),read(viejas/'registro.json'))for d in g if 'salidas'in d}
 ind=cKDTree(w.obj['matrix'][:,9::2])
 ret={}
 for ref in (lista or orden):
  doc=sols[ref]
  ret[ref]=glosa(doc,w,ind,edi,urbanas[doc['k']],caja)
 return dict(mundo=wr['wrp'],base=wr['alturas'],zonas=ret)
def pagina_entornos(d,web):
 from volumen_n import PAGINA
 s=T/web if web!='publico'else OUT
 data=json.dumps(d,ensure_ascii=False,separators=(',',':'),allow_nan=False).replace('</','<\\/')
 assert PAGINA.count('DATOS_DE_ENTORNOS')==1
 v=outdata(s/'Entornos.html',PAGINA.replace('DATOS_DE_ENTORNOS',data).encode('utf-8'))
 assert json.loads(v.read_text('utf8').split('const data=')[1].split(';\nconst $=')[0])==d
 print('Maqueta',sha(v),v.stat().st_size,flush=True)
 return sha(v)
def publicar(caja,web,lista):
 d=reunir(caja,lista)
 if lista:return
 assert len(d['zonas'])==14
 s=T/web if web!='publico'else OUT
 save(s/'Entornos.json',d)
 return pagina_entornos(d,web)
if __name__=='__main__':publicar(*sys.argv[1:3],sys.argv[3:])
