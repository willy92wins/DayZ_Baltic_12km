from pathlib import Path
src=Path('ventanas.py').read_text('utf8')
src=src.replace('from contacto import *','from nuevoagua import *').replace("g=np.load('nuevo.npy')","g=np.load('definitivo.npy')")
src=src.replace('zones=[',"""zones=[
 (3,'Pliussa · Unión recuperada',1087,81,.98,.14,'Dos piezas a 2,45 m dejaban 6 m sin lámina. La nueva superficie cubre el paso y el fondo continúa por la diagonal hacia el sur.'),
 (2,'Tosna · Unión recuperada',42766,72,.92,.43,'El agua baja 5 cm entre el extremo de grava y la lámina inferior. El contacto con la pieza anterior mide 3,82 m de ancho.'),""")
src=src.replace('   angle=np.arctan2(-nz,-nx)+shift',"""   if idx==1087:
    x,y,z=2017.5,2.45,5133.;nx,nz=.96,-.28
   if idx==42766:
    x,y,z=10053.,1.425,8594.;nx,nz=.55,.835
   angle=np.arctan2(-nz,-nx)+shift""")
src=src.replace('  curve=dict(span=size',"""  if idx in [1087,42766,1125,42733]:
   k=0 if x<5000 else 1
   t=np.load(Q/(str(targets[k])+'.npy'))
   face=t[np.linalg.norm(t[:,0,::2]-[x,z],axis=1)<224]
   data=(face-origin).reshape(-1,3)
   buf.append(np.column_stack([data[:,0],data[:,1],-data[:,2],data[:,1],np.full(len(data),5)]))
   level=np.maximum(level,lamina(face,pts));mask=level>0
  curve=dict(span=size""")
src=src.replace('El ensanche de la vaguada se detiene antes de la zona de marea protegida.','Las celdas que tocan el agua de marea conservan su forma. Todavía se aprecian dientes en esa parte de la orilla.').replace("save('ventanas.json',out)","save('ventanas_final.json',out)")
exec(compile(src,'ventanas_final.py','exec'))
