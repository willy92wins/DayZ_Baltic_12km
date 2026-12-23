"""Puertas de edificios. Las hojas se dibujan cerradas, con eje y colisión comunes."""
from taller_v import *
def paso(t,desc,axis,fix,lo,hi,h,style='green',open_to=1,sill=0,doble=None,abierto=1,inversa=False):
 assert axis in ('x','y')and open_to in (-1,1) and h>=2 and hi-lo>.74
 depth=(hi-lo)
 if doble is None:doble=depth>1.52
 if style=='cafe':panel='steel'
 elif style=='vidrio':panel='green'
 elif style=='fabrica':panel='roll'
 else:panel=style
 glazed=style in ('vidrio','cafe')
 metal=style in ('cafe','fabrica','enamel','green','rust','steel')
 u=np.array([1.,0.,0.])if axis=='x'else np.array([0.,1.,0.])
 v=np.array([-u[1],u[0],0.])
 origin=np.array([0.,fix,sill])if axis=='x' else np.array([fix,0.,sill])
 def a(x,d,z):return origin+x*u+d*v+[0,0,z]
 def bx(n,m,x,d,z,w,b,c,**kw):
  t.box(n,m,a(x,d,z),(w,b,c),yaw=0 if axis=='x' else -90,**kw)
 def tube(n,m,p,q,rad,s=10,**kw):t.rod(n,m,a(*p),a(*q),rad,s,**kw)
 # La jamba es un elemento fijo en el paramento. Las dos caras del tirador pertenecen a la hoja.
 marco='iron' if metal else 'oak'
 for x in [lo-.033,hi+.033]:bx('Cerco',marco,x,0,h*.5,.065,.315,h)
 bx('Cargadero',marco,(lo+hi)*.5,0,h+.036,depth+.13,.314,.072)
 # Los rebajes reciben las hojas cerradas sin ocupar su recorrido al girar.
 for x in (lo+.024,hi-.024):bx('Galce',marco,x,.087*open_to,h*.5,.051,.041,h,tier=3)
 bx('Tope del dintel',marco,(lo+hi)*.5,.087*open_to,h-.012,depth-.097,.041,.027,tier=3)
 leaf=depth/(2 if doble else 1); H=h-.033
 for sign in ([1,-1] if doble else [-1 if inversa else 1]):
  bn='doors'+str(len(t.doors)+1)
  hinge=lo+.034 if sign==1 else hi-.034
  end=hinge+sign*(leaf-(.0378 if doble else .041))
  middle=(hinge+end)/2;W=abs(hinge-end)
  # Eje en la arista del marco, fuera del espesor del muro para abrir en ángulo recto.
  d=.151*open_to
  low=.022
  def panelbox(n,m,x,y,z,w,b,c,**kw):bx(n,m,x,d+y,z+low,w,b,c,bone=bn,**kw)
  def tubo(n,m,p,q,r,s=10):tube(n,m,(p[0],p[1]+d,p[2]+low),(q[0],q[1]+d,q[2]+low),r,s,bone=bn,tier=2)
  panelbox('Hoja física',panel,middle,0,H/2,W,.056,H,solid=True,visible=False)
  if glazed:
   # Traviesas de espesor real y vidrio independiente, con zócalo de chapa.
   for x in [hinge+sign*.036,end-sign*.036]:
    panelbox('Montante de cristal',panel,x,0,H*.5,.072,.062,H)
   for z,ht in [(.103,.206),(H-.044,.088),(.988,.061)]:
    panelbox('Cercos del cristal',panel,middle,0,z,W-.144,.062,ht)
   for bot,top in [(.206,.9575),(1.0185,H-.088)]:
    panelbox('Cristal de puerta','glass',middle,0,(bot+top)/2,W-.144,.01,top-bot)
   if style=='vidrio':
    panelbox('Montante intermedio',panel,middle,0,H*.52,.034,.049,H-.318)
    panelbox('Travesaño superior',panel,middle,0,H-.57,W-.144,.048,.036)
  else:
   panelbox('Tablero de puerta',panel,middle,0,H/2,W,.052,H,shift=(.074*len(t.doors),.113))
   for side in (-1,1):
    for x in (hinge+sign*.031,end-sign*.031):panelbox('Montante',marco if panel=='roll'else panel,x,side*.032,H*.5,.062,.015,H,tier=3)
    for z in (.08,H-.08,.94):
     panelbox('Peinazo',marco if panel=='roll'else panel,middle,side*.033,z,W-.124,.016,.083,tier=3)
    if panel not in ('roll','leaf','office'):
     for z,ht in [(.51,.55),((H+.94)/2,H-1.30)]:
      for x in (middle-W*.35,middle+W*.35):panelbox('Bisel vertical',panel,x,side*.029,z,.019,.009,ht,tier=2)
      for zz in (z-ht/2,z+ht/2):panelbox('Bisel de cuarterón',panel,middle,side*.029,zz,W*.70,.011,.019,tier=2)
   if panel=='roll':
    for j in range(1,10):panelbox('Nervio de portón','iron',middle,d*-.28,H*j/10,W-.126,.023,.024,tier=2)
  for zh in (.235,H*.53,H-.214):
   tubo('Gozne','iron',(hinge,.028*open_to,zh-.061),(hinge,.028*open_to,zh+.061),.018,10)
  latch=end-sign*(.043 if glazed else .105)
  for side in (-1,1):
   panelbox('Placa de cerradura','iron',latch,side*.039,.976,.052,.016,.196,tier=2)
   if glazed:
    for z in (.889,1.203):tubo('Base de tirador','steel',(latch,side*.033,z),(latch,side*.104,z),.013)
    tubo('Tirador curvo','steel',(latch,side*.104,.89),(latch,side*.104,1.2),.016)
   else:
    tubo('Espiga de pomo','steel',(latch,side*.035,1.004),(latch,side*.102,1.004),.015)
    tubo('Manilla','steel',(latch+sign*.012,side*.098,1.004),(latch-sign*.135,side*.098,1.004),.014)
   tubo('Ojo de llave','black',(latch,side*.047,.93),(latch,side*.051,.93),.007)
  base=a(hinge,d,low);top=a(hinge,d,H+low)
  t.memory(bn+'_axis',[base,top]);t.memory(bn+'_action',[a(middle,d,1.105)]);t.memory(bn,[a(latch,d,1.036)])
  angle=-sign*open_to*math.pi/2
  t.doors.append(dict(bone=bn,paso=desc,fijo=fix,axis=axis,lo=lo,hi=hi,altura=h,base=sill,ancho=W,alto=H,eje=base,angulo=angle,manilla=a(latch,d,1.036),mitad=a(middle,d,low+H/2),abierta=abierto,material='Metal' if metal else 'Wood'))
def unir(m,gemelo,hojas):
 # Ejemplo operativo en CementWorks_ExpeditionA. Una selección por eje y otra que abarca el par.
 assert len(hojas)==2 and len(set(hojas))==2
 acciones=[]
 for l in m.lods:
  r=kind(l)
  if r not in (GEOM,VIEW,FIRE,MEM) and abs(r/5.e15-1)>.00001:continue
  if not any(n in l.selections for n in hojas):continue
  assert gemelo not in l.selections
  hojas_l=[l.selections[n] for n in hojas]
  assert not set(hojas_l[0].points).intersection(hojas_l[1].points)
  sel=l.new_selection(gemelo)
  for s in hojas_l:
   sel.points.update(s.points);sel.faces.update(s.faces)
  if r==MEM:
   for n in hojas:
    a=l.selections.pop(n+'_action')
    assert len(a.points)==1
    acciones.extend([v.coords for v in a.points])
   # Ambos tiradores conservan su propio punto y comparten el origen del sonido.
   centro=A([p.coords for p in sel.points]).mean(0)
   l.set_selection(gemelo+'_action',point_idx=[point(l,centro)])
 assert len(acciones)==2
def emparejar(t):
 grupos=defaultdict(list)
 for d in t.doors:grupos[d['paso']].append(d)
 for n,g in enumerate(grupos.values(),1):
  assert len(g) in (1,2)
  if len(g)==1:
   g[0]['fuente']=g[0]['bone']
   continue
  a,b=g
  assert a['angulo']*b['angulo']<0 and a['abierta']==b['abierta'] and a['material']==b['material']
  assert all(a[u]==b[u]for u in ('axis','fijo','lo','hi','altura','base'))
  joint='doorstwin'+str(n)
  unir(t.m,joint,[d['bone']for d in g])
  for d in g:d['fuente']=joint
def cfg(t):
 emparejar(t)
 src=t.src;pr=src.name
 p=src/'config.cpp';s=p.read_text('utf-8-sig')
 if not t.doors:
  if t.proxies and 'DZ_Structures_Furniture"'not in s:
   assert s.count('"DZ_Structures"')==1
   output(p,s.replace('"DZ_Structures"','"DZ_Structures","DZ_Structures_Furniture"'))
  return
 cls=re.search('class\\s+(Land_[A-Za-z0-9_]+)\\s*:\\s*HouseNoDestruct',s,re.I)[1]
 title=re.search('displayName\\s*=\\s*"([^"]+)"',s,re.I)
 title=title[1]if title else t.k
 requires=re.search(r'requiredAddons\[\]\s*=\s*\{(.*?)\}',s,re.I|re.S)
 addons=list(dict.fromkeys((re.findall('"([^"]+)"',requires[1])if requires else [])+['DZ_Data','DZ_Structures','DZ_Structures_Furniture','DZ_Surfaces']))
 anims=[];bones=[];config=[];dmg=[];hechas=set()
 for row in t.doors:
  n=row['bone'];a=row['angulo'];m=row['material']
  bones.append(f'"{n}",""')
  slide='desliza'in row;fuente=row['fuente']
  if slide:anims.append(f'   class {n} {{ type="translation"; selection="{n}"; source="{n}"; axis="{n}_axis"; memory=1; minValue=0; maxValue=1; offset0=0; offset1=1; }};')
  else:anims.append(f'   class {n} {{ type="rotation"; selection="{n}"; source="{fuente}"; axis="{n}_axis"; memory=1; minValue=0; maxValue=1; angle0=0; angle1={a:.9f}; }};')
  if fuente in hechas:continue
  hechas.add(fuente);twin=n!=fuente;n=fuente
  timbre='Twin' if twin else 'Small'
  if slide:config.append('   class '+n+' { displayName="Door"; component="'+n+'"; soundPos="'+n+'_action"; animPeriod=1.5; initPhase=0; initOpened=1; soundOpen="doorWoodSlideOpen"; soundClose="doorWoodSlideClose"; soundLocked="doorWoodRattle"; soundOpenABit="doorWoodSlideOpenABit"; };')
  else:config.append('   class '+n+' { displayName="Door"; component="'+n+'"; soundPos="'+n+'_action"; animPeriod=1.1; initPhase=0; initOpened='+str(row['abierta'])+'; '+' '.join(f'sound{s}="door{m}{timbre}{v}";' for s,v in [('Open','Open'),('Close','Close'),('Locked','Rattle'),('OpenABit','OpenABit')])+' };')
  dmg.append('    class '+(n.replace('doorstwin','twin')if twin else n.replace('doors','door'))+' { class Health { hitpoints=1000; transferToGlobalCoef=0; }; componentNames[]={"'+n+'"}; fatalInjuryCoef=-1; class ArmorType { class Projectile { class Health { damage=3; }; }; class Melee { class Health { damage=2; }; }; }; };')
 out='class CfgSkeletons {\n class '+pr+'_frames { isDiscrete=1; skeletonInherit=""; skeletonBones[]={'+','.join(bones)+'}; };\n};\nclass CfgModels {\n class Default { sectionsInherit=""; sections[]={}; skeletonName=""; };\n class '+pr+': Default {\n  skeletonName="'+pr+'_frames";\n  class Animations {\n'+'\n'.join(anims)+'\n  };\n };\n};\n'
 output(src/'model.cfg',out)
 h='class CfgPatches {\n class '+pr+' { units[]={"'+cls+'"}; weapons[]={}; requiredVersion=0.1; requiredAddons[]={'+','.join('"'+v+'"'for v in addons)+'}; };\n};\n'
 h+='class CfgVehicles {\n class HouseNoDestruct;\n class '+cls+': HouseNoDestruct {\n  scope=2; displayName="'+title+'"; model="\\'+pr+'\\'+pr+'.p3d";\n  class Doors {\n'+'\n'.join(config)+'\n  };\n'
 h+='  class DamageSystem {\n   class GlobalHealth { class Health { hitpoints=1000; }; };\n   class GlobalArmor { '+' '.join('class '+k+' { class Health { damage=0; }; class Blood { damage=0; }; class Shock { damage=0; }; };'for k in ('Projectile','Melee','FragGrenade'))+' };\n   class DamageZones {\n'+'\n'.join(dmg)+'\n   };\n  };\n };\n};\n'
 output(p,h)
