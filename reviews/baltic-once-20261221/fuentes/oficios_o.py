"""Madera a escala de la pieza y caras lisas sólo en piezas de revolución. Los cascos físicos son independientes."""
from acabado_o import cambio
PERFIL="""
# Normales de dibujo para cilindros, asas, corchos y aros. Respetar cantos de 48 grados o más.
def redondeos(n,v,pol):
 nombres={'Corona con cintas','Cabo en adujas','Boyarín de corcho pintado','Caja de manómetro',
 'Cántaro repujado','Nervio de cántaro','Muñón del cántaro','Asa de la tapa','Arco oscilante de transporte',
 'Tanque horizontal','Aro de la camisa','Volante de cierre','Grifo de lavado','Colector','Salida del tanque',
 'Retorno exterior','Vástago','Cuadrante de balanza','Registro superior','Reflector esmaltado'}
 if n not in nombres:return
 # La inversión Y-Z del exportador cambia el signo del producto vectorial.
 w=v[:,[0,2,1]]
 ns=[];ady=[[]for p in w]
 for ix,f in enumerate(pol):
  a,b,c=w[list(f[:3])]
  ns.append(unit(np.cross(b-a,c-a)))
  for j in f:ady[j].append(ix)
 ns=np.array(ns)
 res=[]
 for ix,f in enumerate(pol):
  d={}
  for j in f:
   con=ns[ady[j]]
   su=unit(con[(con@ns[ix])>.6691306].sum(0))
   assert np.isfinite(su).all() and su@ns[ix]>.66
   d[j]=su
  res.append(d)
 return res
"""
RECURSOS=r"""
 # Escenario local mínimo y desechable. Únicamente rutas utilizadas por el objeto.
 import re
 paths=set()
 for k in roles:
  tex,mt=routes(k)
  if tex.startswith('dz'):paths.add(tex)
  if mt.startswith('dz'):paths.add(mt)
 for rv in SRC.glob('*.rvmat'):
  paths.update(re.findall(r'"(dz[^"]+)"',rv.read_text(encoding='ascii'),re.I))
 for name in ['wood','concrete']:
  paths.add('dz/data/data/penetration/'+name+'.rvmat')
 for name in list(paths):
  if name.lower().endswith('.rvmat'):
   for x in re.findall(rb'dz[\\/][a-zA-Z0-9_./\\-]+\.(?:paa|bisurf)',(ROOT/name).read_bytes(),re.I):
    paths.add(x.decode('ascii'))
 paths.add('dz/surfaces/data/roadway/'+('wood_planks_ext.paa'if PRE.endswith('kr01')else'ceramic_tiles_int.paa'))
 for rel in paths:
  out=project/rel
  assert out.resolve().is_relative_to(project.resolve())and (ROOT/rel).resolve().is_relative_to((ROOT/'dz').resolve())
  out.parent.mkdir(parents=True,exist_ok=True)
  if not out.exists():shutil.copyfile(ROOT/rel,out)
"""
def juego(p):
 s=p.read_text('utf8');a=s.index(" for name in ['core','bin'");b=s.index(' for src in SRC.iterdir():',a)
 cambio(p,(s[a:b],RECURSOS),("def mlod():",PERFIL+"\ndef mlod():"),
 ("s=None,rev=False):","s=None,rev=False,suaves=None):"),
 (" for idx,st in zip(ids,uv):",""" for esquina,(idx,st) in enumerate(zip(ids,uv)):
  if suaves is not None:
   nn=suaves[esquina]
   assert nn@n>.66
   ni=len(lod.facenormals);lod.facenormals.append(tuple(nn))"""),
 ("   for j,ff in enumerate(pol):","""   suaves=redondeos(n,v,pol)
   for j,ff in enumerate(pol):"""),
 ("face(lod,keys,p,u,*routes(k))","face(lod,keys,p,u,*routes(k),suaves=[suaves[j][jj] for jj in inds] if suaves is not None else None)"))
def materia(c,kr):
 p=c/'materia.py'
 v=p.read_text('utf8');a=v.index('   im=paa(ROOT/tex)');b=v.index("   native([TOOLS/'ImageToPAA",a)
 metal='metal/metal03' if kr else 'metal/metal08'
 extra=f"""roles.update(pintura=('{metal}',1.65),duro=('wood/wood_brown',1.31),madera=('wood/planksold_01',2.52))
"""
 if not kr:extra+="roles['acero']=('metal/metal05',1.45)\n"
 cambio(p,("def routes(k):",extra+"def routes(k):"),
 (v[a:b],"""   native([TOOLS/'ImageToPAA/ImageToPAA.exe',ROOT/tex,CACHE/(k+'.png')])
  else:
   import shutil
   dest=OUT/'Arte'/(Path(tex).stem+'.png')
   assert dest.is_file()
   shutil.copyfile(dest,CACHE/(k+'.png'))
"""),
 ("  for i,t in enumerate(values,1):", """  if k in ('madera','duro','pintura'):
   values[4]=neutral+'(0.7,0.06,0.25,1,SMDI)'
  if k=='acero':
   values[4]=neutral+'(0.92,0.22,0.39,1,SMDI)'
   body=body.replace('diffuse[]={1,1,1,1}','diffuse[]={0.79,0.89,0.96,1}')
  for i,t in enumerate(values,1):"""))
 p=c/'taller.py'
 cambio(p,(" if not roles[k][0]:im.image.pack()",""" if not roles[k][0]:im.image.pack()
 else:im.image.filepath='//../../cache/'+k+'.png'"""),
 ("compress=True)","compress=True,relative_remap=False)"),
 (" tree.links.new(im.outputs['Color'],bs.inputs['Base Color'])",""" if k=='acero':
  mix=tree.nodes.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1;mix.inputs[2].default_value=(.79,.89,.96,1)
  tree.links.new(im.outputs['Color'],mix.inputs[1]);tree.links.new(mix.outputs[0],bs.inputs['Base Color'])
 else:tree.links.new(im.outputs['Color'],bs.inputs['Base Color'])"""))
 if kr:cambio(p,("if k in ('aro','cordel') and 'Corona' in n:","if n in ('Cabo en adujas','Corona con cintas','Boyarín de corcho pintado'):"))
 else:cambio(p,("if k=='acero' and ('Cántaro' in n or 'Tanque' in n):","if n in ('Cántaro repujado','Nervio de cántaro','Asa de la tapa','Arco oscilante de transporte','Tanque horizontal','Aro de la camisa','Colector','Volante de cierre','Salida del tanque','Retorno exterior'):"))
 cambio(c/'vanilla_local.py',("los siete PNG","los PNG"),(" im=paa(p);im.thumbnail((1024,1024));im.save(CACHE/(k+'.png'))"," native([TOOLS/'ImageToPAA/ImageToPAA.exe',p,CACHE/(k+'.png')])"))
 cambio(c/'comprobar_blend.py',("p=out/'Verificacion.json'", """for im in b.data.images:
 if im.source=='FILE' and im.filepath and not im.packed_file:
  src=Path(b.path.abspath(im.filepath)).resolve()
  assert src.is_file() and src.parent==box.resolve()/'cache',im.filepath
p=out/'Verificacion.json'"""))
def formas(c,kr):
 p=c/('estacion.py' if kr else 'lecheria.py')
 if kr:
  cambio(p,("  if mode=='horizontal':f=[z[::-1]for z in f]","  if mode=='vertical':f=[z[::-1]for z in f]"),
  ("major=32 if level==1 else 20;minor=8 if level==1 else 6","major=(28 if level==1 else 16) if mode=='horizontal' else (32 if level==1 else 20);minor=(7 if level==1 else 5)if mode=='horizontal'else (8 if level==1 else 6)"),
  ("1.27+.055*j","1.272+.059*j"),
  ("y+.06,.02,.86","y+.06,0,.86"),
  ("x=5.80+j*.237;y=.85-.09*(j%2)","x=5.815+j*.246;y=(.86,.646,.995)[j]"),
  ("  beam('Espiga del boyarín'", """  # Aro de asiento bajo cada corcho. Los tres apoyan sobre el banco.
  beam('Asiento del flotador','cordel',(x,y,.935),(x,y,.952),.12,sides=12,detail=1)
  beam('Espiga del boyarín'"""),
  ("  beam('Tirador de cajón'", """  for xx in (x-.065,x+.065):beam('Patilla del cajón','hierro',(xx,.343,.68),(xx,.392,.68),.018,sides=6,detail=2)
  beam('Tirador de cajón'"""),
  (" box('Pie de tornillo", """ for yy in (.39,1.14):
  box('Guía de cajón','duro',4.54,6.53,yy,yy+.065,.768,.812)
 for yy in (.613,.925):
  box('Junta de banco','hierro',4.503,6.567,yy,yy+.006,.93,.936,False,1)
 for xx in (4.619,6.453):
  for yy in (.462,.842,1.113):beam('Clavo de banco','hierro',(xx,yy,.933),(xx,yy,.937),.018,sides=6,detail=1)
 for xx in (4.692,4.876):
  for yy in (.41,.624):beam('Tirafondo','cierre',(xx,yy,1.02),(xx,yy,1.048),.028,sides=6,detail=1)
 box('Pie de tornillo""".replace("'Tirafondo','cierre'","'Tirafondo','hierro'")),
  (" box('Armario de señales'", """ for xx in (6.878,7.36):
  for yy in (.589,1.904):box('Pie de armario','hierro',xx-.029,xx+.029,yy-.029,yy+.029,0,.292)
 box('Armario de señales'"""),
  (" return pieces,road",""" # Una misma veta sigue el largo de los pies y de cada superficie de trabajo.
 nombres={'Pata de banco','Banco de radio','Anaquel de redes','Pie de estante','Pata de banco de aparejos','Encimera de aparejos','Travesaño de banco','Aguja de remallar','Bandeja de señales'}
 pieces[:]=[(n,('duro' if k=='madera' and n in nombres else k),v,f,c,u) for n,k,v,f,c,u in pieces]
 return pieces,road"""))
 else:
  cambio(p,("ns=ns if level<3 else 10","""if n=='Nervio de cántaro' and level>=3:return
  ns=ns if level==1 else (16 if level==2 else 10)"""),
  ("  faces.extend([list(reversed(range(ns))),list(range(len(v)-ns,len(v)))])","  if n!='Nervio de cántaro':faces.extend([list(reversed(range(ns))),list(range(len(v)-ns,len(v)))])"),
  ("[(0,rr-.01),(.009,rr),(.024,rr-.002)]","[(0,rr-.011),(.009,rr),(.024,rr-.011)]"),
  ("np.linspace(0,pi,21 if level<3 else 11)","np.linspace(0,pi,21 if level==1 else 13 if level==2 else 9)"),
  ("positions,.019,7,3","positions,.019,7 if level==1 else 5,3"),
  ("pts2,.015,6,3","pts2,.015,6,2"),
  ("5.52,1.23,.14","5.52,1.23,0"),("7.94,1.23,.12","7.94,1.23,0"),
  ("(4.72,3.75,.05)","(4.72,3.75,0)"),
  (" for x in [-3.62,5.52]:", """ for x in (5.52,7.94):
  for z in (.12,.74,1.74):
   beam('Abrazadera del colector','hierro',(x,1.23,z-.015),(x,1.23,z+.015),.084,sides=10,detail=2)
   beam('Anclaje del colector','hierro',(x,1.12,z),(x,1.23,z),.018,sides=6,detail=2)
 for xx in (5.51,8.094):
  for yy in (1.395,1.583,1.773,1.957):beam('Remache','hierro',(xx,yy,.825),(xx,yy,.84),.026,sides=6,detail=1)
 for x in [-3.62,5.52]:"""),
  ("  beam('Vástago','acero',(x,y-.025,z)", """  beam('Tuerca hexagonal','acero',(x,y+.089,z),(x,y+.11,z),.046,sides=6,detail=1)
  beam('Vástago','acero',(x,y-.078,z)"""),
  ("box('Tabla de banco','madera'","box('Tabla de banco','duro'"))
  cambio(c/'juego.py',("physmat='wood' if k=='madera'","physmat='wood' if k in ('madera','duro')"))
 cambio(p,(" return a/roles[k][1]", """ if k=='duro':
  # Las fibras de wood_brown discurren sobre V. Al girar el corte se conserva el largo de la pieza.
  long=np.argmax(np.ptp(v,axis=0))
  ax=([1,2],[0,2],[0,1])[axis]
  if ax[0]==long:a=np.column_stack((-a[:,1],a[:,0]))
  a+=np.array([.31,.47])*np.sin(v[0].sum()*7.2)
 return a/roles[k][1]"""))
