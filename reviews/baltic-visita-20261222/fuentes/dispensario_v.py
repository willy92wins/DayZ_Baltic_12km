from puertas_v import *
def editar(d,cut,swap):
 p=d/'architecture.py'
 # Tragaluz escalonado en el testero derecho. El tabique lateral termina en un paño ciego.
 swap(p,("    wall('Testero','y',x,front,back,-.36,3.65,wg)","    wg=[(-2.87,-1.59,1.05,2.64),(1.32,2.72,1.05,2.64)] if x==west else [(-1.35,-.28,3.23,3.56),(1.22,2.66,1.98,3.03)]\n    wall('Testero','y',x,front,back,-.36,3.65,wg)"),
 ("(-3.9,-2.45,1,2.65)","(-5.09,-3.65,1,2.65)"),
 ("y=3.66-i*.295;h=", "y=3.27-i*.266;h="),("7.46,y-.295,8.85","7.46,y-.266,8.85"))
 swap(d/'clinic.py',('ax,bx=-4.04,-2.36','ax,bx=-5.19,-3.55'))
 # El faldón bajo crece hasta z=4,37. Subimos solo el alféizar del lado sobre la consulta.
 swap(p,("gaps=[(-1.3,-.05,4.16,6.11)]","sillar=4.535 if x==L else 4.16\n    gaps=[(-1.3,-.05,sillar,6.11)]"),
 ("'Ventana lateral','y',x,-1.3,-.05,4.16,6.11","'Ventana lateral','y',x,-1.3,-.05,sillar,6.11"),
 ("prism('Peldaño archivo','hardwood'","prism('Peldaño archivo','cement'"))
 # La bandeja del antiguo mostrador compartía nombre con los testeros estructurales.
 swap(d/'clinic.py',("box('Testero','metal',2.8+i*","box('Testero de bandeja','metal',2.8+i*"))
def filtrar(n,q):
 if n=='Patas':return False
 if n.startswith(('Hoja abierta','Jamba ','Dintel ')):return False
 return n in ('Foyer|Service slab left|Service slab right|Entrance bridge|Umbral|Calle|Cristalera|Espera|Testero|Patio|Separación curas|Consultas|Alicatado|Pavimento de curas|Archivo suelo|Archivo fachada|Ventana de archivo|Archivo testero|Ventana lateral|Archivo patio|Peldaño archivo|Cubierta curas|Junta alzada|Cumbrera|Canalón|Cubierta patio|Cubierta archivo|Faldón testero|Bajante|Codo|Abrazadera|Reparación silicato|Pilar marquesina|Marquesina|Correa|Poste servicio|Velo de carga|Placa esmaltada|Tornillo|Bandó zócalo|Albardilla del zócalo|Zócalo testero|Ventilación|Collarín|Remate de ventilación|Pletina|Sombrerete|Coulure du zinc|Ventana condenada|Encuentro del archivo|Guardacanto de esquina'.split('|'))
def detalle(t):
 paso(t,'Plaza','x',-3.86,-2.05,.05,2.55,'vidrio',-1)
 paso(t,'Servicio','x',4.53,3.10,4.90,2.55,'paint',1)
 p=t.prop
 # El pasillo principal abarca la puerta, el giro hacia recepción y el acceso de servicio.
 p('hospital_transport_bed',-6.57,-2.74,.011,90)
 p('radiator',-6.12,-3.52,.112,180)
 p('sink',-8.626,-.73,.54,-90)
 p('lekarnicka',-8.737,-.80,1.26,-90)
 p('metalcase_01',-8.10,.303,.011,0)
 p('case_d',-6.69,.404,.011,0)
 p('medical_table',-5.31,.27,.011,0)
 p('patient_monitor',-8.31,-2.74,.011,-90)
 p('anatomy_poster_1',-5.34,.6028,1.27,0)
 p('desk_office',-6.63,2.68,0,0)
 p('office_chair',-6.44,3.48,0,-13)
 p('library_a',-8.41,4.198,0,180)
 p('student_chair',-5.96,1.86,0,183)
 # La mesa de admisión original se sustituye junto con todos sus accesorios.
 p('desk_office',1.65,-1.43,0,0)
 p('office_chair',1.66,-.629,0,4)
 p('student_chair',1.614,-2.273,0,177)
 p('hospital_bench',-1.001,4.084,0)
 p('hospital_bench',.29,4.084,0)
 p('hospital_bench',5.56,-3.42,0,180)
 p('school_clock',2.08,-3.686,2.79,180)
 # Estanterías a un lado de la ventana superior. Cajas contra la pared, fuera del giro.
 for x in (4.25,5.25,6.25):p('library_a_open' if x==5.25 else 'library_a',x,2.095 if x==5.25 else 2.30,3.47,180)
 p('paperbox_01_small_closed',1.71,1.84,3.47,-8)
 p('paperbox_01_small_open',2.53,1.85,3.47,5)
 # El lateral de la escalera es de obra enlucida. Guardavivos, huellas y rodapié siguen la pendiente.
 for j in range(20):
  y=3.27-j*.266;h=(j+1)*.1735
  t.box('Enlucido de zanca','cream',(7.437,y-.133,h/2),(.044,.266,h),tier=3)
  t.box('Vierteaguas de huella','stone',(8.155,y-.126,h+.006),(1.404,.281,.012),tier=3,shift=(j*.156,.17))
  t.box('Guardavivo del peldaño','aged',(8.145,y+.011,h-.010),(1.424,.019,.032),tier=2)
  t.box('Junta de huella','aged',(8.155,y-.025,h+.0127),(1.395,.013,.0014),tier=1)
 for z in (.015,.116):
  t.box('Remate de zócalo','aged' if z>.1 else 'stone',(7.401,.61,z),(.032,5.32,.014),tier=2)
 t.box('Zócalo continuo','stone',(7.402,.61,.065),(.029,5.32,.100),tier=3)
 t.span('Zanca inclinada','stone',(7.41,3.257,.064),(7.41,-2.047,3.365),.039,.098,tier=3)
 # Pasamanos torneado continuo, topes y protección del lado de la planta alta.
 for i in (0,4,8,12,16,19):
  y=3.27-i*.266-.07;h=(i+1)*3.47/20
  t.rod('Montante','iron',(7.43,y,h-.05),(7.43,y,h+.90),.021,10,tier=3)
  t.rod('Casquillo','steel',(7.43,y,h-.01),(7.43,y,h+.044),.036,12,tier=2)
 a=(7.43,3.20,1.0735);b=(7.43,-1.854,4.37)
 t.rod('Pasamanos de roble','oak',a,b,.039,18,tier=3)
 t.span('Protección del tramo','iron',A(a)-[0,0,.39],A(b)-[0,0,.39],.072,.79,visible=False,solid=True)
 for j in range(6):
  y=-1.92+j*.87
  t.rod('Baranda alta','iron',(7.205,y,3.47),(7.205,y,4.42),.023,12,tier=3)
 for h in (3.93,4.42):t.rod('Baranda alta','oak' if h>4 else 'iron',(7.20,-1.92,h),(7.20,2.5,h),.034 if h>4 else .017,14,tier=3)
 t.box('Protección del hueco','iron',(7.205,.29,3.93),(.075,4.42,.97),visible=False,solid=True)
