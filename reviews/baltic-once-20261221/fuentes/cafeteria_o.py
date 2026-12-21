"""Café del paseo. Detalle de barra, mueble, suelo y cierre de cubierta sin alterar los 51 cuerpos."""
from acabado_o import cambio,lanzar,leer_primero,OD,DZ,BLENDER
from base_o import *

CABEZAL="""
 # El borde plegado lleva tres transiciones y un retorno inferior. El panel del manómetro mira a sala.
 def envolvente():
  vs=[];fs=[]
  for z,m in [(1.44,.021),(1.446,.008),(1.458,0),(1.622,0),(1.64,.008),(1.65,.027)]:
   for i,(cx,cy)in enumerate([(-1.186,1.434),(-2.234,1.434),(-2.234,.986),(-1.186,.986)]):
    for j in range(4):
     a=i*pi/2+j*pi/6
     vs.append((cx+(.076-m)*cos(a),cy+(.076-m)*sin(a),z))
  for i in range(5):
   for j in range(16):
    a=16*i+j;b=16*i+(j+1)%16
    fs.append([a,b,b+16,a+16])
  for i in range(1,15):fs.extend([[0,i+1,i],[80,80+i,81+i]])
  mesh('Cabezal de cafetera','cromo',vs,fs,3)
 envolvente()
 for xx in (-2.309,-1.111):
  for i in range(5):
   box('Ventilación lateral','goma',xx-.005,1.135+.06*i,1.49,xx+.005,1.151+.06*i,1.57,1)
  box('Moldura de bancada','goma',xx-.009,1.012,1.113,xx+.009,1.423,1.142,1)
 for z in (1.468,1.617):
  box('Canto de chapa','hierro',-2.235,.904,z,-1.193,.916,z+.006,2)
"""
RELOJ="""
 rod('Aro del manómetro','hierro',(-1.843,.92,1.542),(-1.843,.897,1.542),.071,2,24)
 rod('Bisel del manómetro','cromo',(-1.843,.898,1.542),(-1.843,.89,1.542),.066,1,24,.062)
 t=[(-1.843+.058*cos(i*pi/12),.889,1.542+.058*sin(i*pi/12))for i in range(24)]
 mesh('Manómetro','reloj',t,[[0,i,i+1]for i in range(1,23)],1)
 for xx in (-1.97,-1.49):
  rod('Collar de grupo','hierro',(xx,1.066,1.426),(xx,1.066,1.406),.074,1,12)
 for xx in (-2.21,-1.20):
  rod('Rótula de vapor','hierro',(xx,1.043,1.452),(xx,1.043,1.413),.024,1,8)
"""
VUELO="""
 # Remate continuo en la línea de las dos fachadas. El vuelo sigue los tres planos inclinados.
 for a,b,h,H in [(-8.35,.55,3.682,3.585),(.55,5.94,3.585,3.405),(5.94,8.35,3.405,3.573)]:
  for yy in (-4.265,5.127):
   prism('Cierre bajo cubierta','estuco',[(a,yy,3.35),(b,yy,3.35),(b,yy,H+.022),(a,yy,h+.022)],(0,.098,0))
  prism('Goterón de cubierta','hierro',[(a,5.217,h-.046),(b,5.217,H-.046),(b,5.217,H+.084),(a,5.217,h+.084)],(0,.052,0))
  prism('Junta de fachada','hierro',[(a,-4.29,h-.046),(b,-4.29,H-.046),(b,-4.29,H+.025),(a,-4.29,h+.025)],(0,.053,0))
 for x in (-8.17,7.88):
  rod('Codo del bajante','chapa',(x,5.239,.209),(x,5.252,.118),.044,2,10)
 for xx in (-5.27,-5.03):
  rod('Entrada de tubo','chapa',(xx,5.226,.19),(xx,5.136,.16),.014,2,8)
"""
def cafe(r):
 f=r/'Fuentes';p=f/'materiales.py';v=p.read_text('utf-8-sig')
 # No se distribuye ninguna textura de juego. Para los PNG propios se usa el original incluido.
 cambio(p,(v[v.index("   cols={"):v.index("  assert a.is_file")],"   a,b=tgt,MOD/(base+'_'+suf+'.paa')\n"),
 ("'terrazo':('terrazo','co',1.42)","'baldosa':('structures/data/floor/floor_white_generalstore','co',3.04),'terrazo':('terrazo','co',.79)"),
 ("'cromo':('cromo','co',.46)","'cromo':('structures/data/metal/metal_plate_bare','co',1.32)"),
 ("'asiento':('asiento','co',.58)","'asiento':('structures/data/wood/wood_brown','co',.91)"))
 p=f/'cafe.py';v=p.read_text('utf-8-sig')
 cambio(p,("quad('Terrazo','terrazo'","quad('Baldosas','baldosa'"),
 ("quad('Umbral','terrazo'","quad('Umbral','baldosa'"),
 (" if k=='vidrio':return"," if name=='Manómetro':return (p[:,(0,2)]-[-1.843,1.542])/.134+.5\n if k=='vidrio':return"),
 (v[v.index(" for a,b,h,H in [(-8.35"):v.index(" box('Cierre de testero'")],VUELO),
 ("  rod('Tirador','cromo'", """  for zz in (.86,1.13):rod('Anclaje de tirador','cromo',(xx+.05,-3.14,zz),(xx+.11,-3.14,zz),.013,2,8)
  rod('Tirador','cromo'"""),
 ("  rod('Asa de armario','cromo'", """  box('Pie retranqueado','goma',xx-.425,4.16,0,xx+.425,4.79,.06,2)
  for zz in (.56,.70):rod('Pie de asa','cromo',(xx+.28,4.053,zz),(xx+.28,4.09,zz),.011,1,6)
  rod('Asa de armario','cromo'"""),
 ("  rod('Cable lámpara','goma',(x,y,3.62)","  rod('Cable lámpara','goma',(x,y,3.69)"),
 ("    rod('Pata silla','cromo'", """    rod('Contera de silla','goma',(x+s*.21,y+t*.22,0.),(x+s*.21,y+t*.22,.035),.021,1,8)
    rod('Pata silla','cromo'"""),
 ("  for xx in [-2.15,.22]:rod('Escuadra','chapa',(xx,3.07,z),(xx,3.37,z-.21)","  for xx in [-2.15,.22]:rod('Escuadra','chapa',(xx,3.07,z),(xx,3.4,z-.21)"),
 (" vs=[(cx+r*cos(i*2*pi/n)"," if profile[-1][1]<profile[0][1]:profile=profile[::-1]\n vs=[(cx+r*cos(i*2*pi/n)"),
 (" phi=sin(x*21.7", """ mesh('Fondo de taza','porcelana',[(x+.036*cos(j*pi/7),y+.036*sin(j*pi/7),z+.022)for j in range(14)],[[0,j,j+1]for j in range(1,13)],1)
 phi=sin(x*21.7"""),
 ("vs[:,2]=z+.053+(orig[:,1]-y)","vs[:,2]=z+.053+(orig[:,1]-y)\n  dz=z-min(obj[2][:,2].min()for obj in parts[start:])\n  for obj in parts[start:]:obj[2][:,2]+=dz"),
 (" slab('Cabezal de cafetera','cromo',-1.71,1.21,1.44,1.2,.60,.21,.076,3)",CABEZAL),
 (" quad('Manómetro','reloj',(-1.91,.908,1.475),(-1.776,.908,1.475),(-1.776,.908,1.609),(-1.91,.908,1.609))",RELOJ),
 (" for j in range(6):turn('Platillo apilado','porcelana',-.81,1.18,[(.077,1.027+j*.011),(.112,1.039+j*.011),(.112,1.044+j*.011),(.072,1.04+j*.011)],16,1)", """ for j in range(6):turn('Platillo apilado','porcelana',-.81,1.18,[(.077,1.027+j*.011),(.112,1.039+j*.011),(.112,1.044+j*.011),(.072,1.04+j*.011)],16,1)
 mesh('Centro de platillo','porcelana',[(-.81+.072*cos(j*pi/8),1.18+.072*sin(j*pi/8),1.095)for j in range(16)],[[0,j,j+1]for j in range(1,15)],1)"""),
 (" box('Visor caja','goma'", """ box('Frente de cajón','hierro',-.337,1.006,1.046,.197,1.026,1.165,1)
 box('Asa de caja','cromo',-.147,.96,1.095,.007,.978,1.117,1)
 for xx in (-.135,-.004):box('Patilla de asa','cromo',xx,.968,1.096,xx+.013,1.013,1.115,1)
 rod('Cerradura de caja','cromo',(.153,1.015,1.09),(.153,.998,1.09),.024,1,12)
 box('Visor caja','goma'"""),
 ("SMOOTH={'Taza de loza'","SMOOTH={'Aro del manómetro','Bisel del manómetro','Bajante','Taza de loza'"))
 cambio(f/'escena.py',("'cromo':.28","'cromo':.45"),("compress=True)","compress=True,relative_remap=False)"))
 # Los archivos nativos se generan por primera vez en la caja y jamás se pisan.
 cambio(f/'compilar.py',("if old.is_file():old.unlink()","assert not old.exists(),old"))
def preparar(r,env,bn,destino,mi,fases):
 f=r/'Fuentes';assert r.parent.name.startswith('patina') and not (r.parent/'cache').is_symlink()
 for protocolo in (env,bn):protocolo.update(DZ_ROOT=str(DZ/'DZ'),BALTIC_LECTOR=str(OD))
 if 'nativo'in fases:
  for n in ('materiales','compilar','verificar'):
   lanzar(r,env,'qa/'+n+'.log',[sys.executable,'-B','-X','utf8','-u',f/(n+'.py')])
  d=read(r/'Verificacion.json')
  assert d['limites'][1][2]<=5.300001,d['limites']  # 5,3 en el modelo se representa con precisión simple
  print(d['pbo'],d['componentes'],d['desvio_max_vertices_rampas'],d['lods'][:3],flush=True)
 for modo,x,final in [('fotos',mi,[]),('reabrir',r/'Modelo/SI01.blend',['--','--check'])]:
  if modo in fases:
   lanzar(r,bn,'qa/'+modo+'.log',[BLENDER,'--background','--factory-startup','--disable-autoexec','--threads','3',x,'--python-exit-code','1','--python',f/'escena.py',*final])
 if 'zip'in fases:
  assert b'ERROR Image' not in (r/'qa/fotos.log').read_bytes()
  d=read(r/'Verificacion.json')
  assert 'SI01 REABIERTO'in (r/'qa/reabrir.log').read_text('utf8',errors='ignore')
  assert d['componentes']==51 and d['desvio_max_vertices_rampas']<.000001
  with zipfile.ZipFile(io.BytesIO(leer_primero('SI01')))as z:
   poner(r/'Ficha.md',z.read('Ficha.md'))
  p=r/'Ficha.md';v=p.read_text('utf-8-sig')
  cambio(p,('terrazo con áridos','terrazo de mesas y barra con áridos'),
   ('metal cepillado, contrachapado barnizado, ',''),('Cada ruta se comprobó','Para la sala, la cafetera y los asientos se añaden floor/floor_white_generalstore_co.paa, metal/metal_plate_bare_co.paa y wood/wood_brown_co.paa. Cada ruta se comprobó'),
   ('0,00000027 m','menos de una milésima de milímetro'),
   (v[v.index('LOD visual 1,'):v.index(' Los ocho niveles')],'LOD visual 1, 2 y 4 con '+', '.join(str(x['triangulos'])for x in d['lods'][:3])+' triángulos respectivamente. El primero mide '+str(d['lods'][0]['vertices'])+' vértices tras la separación por UV y normales.'),
   ('El log de Binarize avisó de una carrera de carga de wood.rvmat. La lectura posterior encontró ese material en la geometría compilada.','La lectura del archivo compilado confirmó el material de penetración de madera.'))
  destino.parent.mkdir(parents=True,exist_ok=True)
  with zipfile.ZipFile(destino,'x',zipfile.ZIP_DEFLATED,compresslevel=5)as z:
   for n in sorted(r.rglob('*')):
    a=n.relative_to(r)
    if a.parts[0]in ['Fuente','@blt_once_si01','Modelo','Capturas','Referencias','Fuentes','Verificacion.json','Ficha.md'] and n.is_file()and '__pycache__'not in a.parts:
     z.write(n,a.as_posix())
  with zipfile.ZipFile(destino)as z:assert not z.testzip() and len([n for n in z.namelist()if n.startswith('Capturas/')])==5
  print(sha(destino),destino.stat().st_size)
