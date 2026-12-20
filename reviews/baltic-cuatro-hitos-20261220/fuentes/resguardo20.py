"""Alero del control de personal en la cantera de Slantsy. Espacio para el banco de lámparas."""
from erosion20 import Villa,interiores_ocultos,reducir,np
from cuatro import Z,grabar,sha,read,sys,WORLD
from campo20 import save
import compilar20 as cp
NOMBRE='blc_slantsy_cover'
def crear(k,i):
 m=Villa(i,'K01')
 # A +42 mm, los seis pies descansan en una única solera horizontal.
 f=m.en('Solera bajo el banco')
 f.box(-1.839,1.839,-.629,.643,-.107,.042,'sillarK','concrete',True)
 if i==1:
  for x in (-1.68,-.64,.81,1.68):
   f.box(x-.034,x+.034,-.632,-.623,.011,.036,'hierroK')
 f=m.en('Zapatas del cobertizo')
 alto=lambda z:2.79-.149*z
 for x in (-2.03,2.03):
  for z in (-1.409,.787):
   f.box(x-.158,x+.158,z-.158,z+.158,-.354,.104,'sillarK','concrete',True)
   f.box(x-.068,x+.068,z-.068,z+.068,.098,alto(z)-.087,'verdeK','iron',True)
   if i<3:
    f.box(x-.139,x+.139,z-.134,z+.134,.101,.136,'hierroK',None,True)
    f.box(x-.071,x+.071,z-.071,z+.071,.137,.46,'hierroK')
    for h in (.551,.759):f.box(x-.071,x+.071,z-.071,z+.071,h,h+.085,'huesoK')
    if i==1:
     for u in (-.094,.094):
      for v in (-.093,.093):
       f.tube((x+u,z+v,.123),(x+u,z+v,.171),.014,'aceroK',6)
  if i<4:f.beam((x,-1.774,alto(-1.774)-.141),(x,1.05,alto(1.05)-.141),.132,.145,'hierroK',shade=True)
  if i<3:
   f.beam((x,-1.407,2.204),(x,-.69,2.753),.061,.069,'verdeK',shade=True)
   f.beam((x,.78,2.151),(x,.213,2.591),.052,.069,'verdeK')
 f=m.en('Trasera de tablón y refuerzos')
 f.box(-2.01,2.01,.694,.776,.064,2.364,'maderaK','wood',True)
 if i<4:
  for h in (.202,1.94):f.box(-2.036,2.036,.759,.869,h,h+.087,'hierroK',None,True)
  f.beam((-1.982,.862,.22),(1.975,.862,1.983),.069,.069,'verdeK',shade=True)
  f.box(-2.14,2.14,-1.483,-1.338,2.738,2.88,'hierroK',None,True)
 if i<3:
  for j,x in enumerate(np.linspace(-1.91,1.91,24)):
   f.box(x-.073,x+.073,.662-.005*(j%3),.704,.104-.022*(j%4),2.351,'maderaK'if j not in (7,11,14,15)else 'colaK')
  f.panel(-1.84,-.336,.128,1.31,.642,'salitre')
  f.box(-2.33,2.33,-1.809,-1.744,2.787,2.984,'verdeK',None,True)
  f.box(-2.32,2.32,-1.813,-1.805,2.844,2.896,'huesoK')
 if i==1:
  f.tube((-1.004,.51,2.448),(1.016,.51,2.448),.014,'hierroK',6)
  f.box(-.934,.934,.284,.546,2.334,2.414,'aceroK')
  f.box(-.872,.872,.347,.486,2.31,2.338,'huesoK')
  for x in (-.775,.775):f.tube((x,.413,2.409),(x,.413,2.608),.012,'hierroK',6)
  f.tube((-2.225,1.09,2.471),(2.259,1.09,2.471),.064,'aceroK',9)
  f.tube((2.169,1.09,2.48),(2.169,1.09,.176),.061,'hierroK',8)
  f.tube((2.169,1.09,.194),(2.336,1.282,.097),.063,'hierroK',8)
 f=m.en('Faldón de chapa con goterón')
 a,b=-1.783,1.103
 m.prism(np.array([[-2.331,a,alto(a)],[2.331,a,alto(a)],[2.331,b,alto(b)],[-2.331,b,alto(b)]]),[0.,0.,-.084],'zincK','metalplate',True)
 if i<3:
  for x in np.linspace(-2.312,2.312,8):
   f.beam((x,a,alto(a)+.002),(x,b,alto(b)+.002),.033,.042,'aceroK')
  if i==1:
   for x in [-1.604,.29,1.18]:
    z=-1.581+.21*x
    v=np.array([[x,z,alto(z)],[x+.34,z,alto(z)],[x+.34,z+.65,alto(z+.65)],[x,z+.65,alto(z+.65)]])
    m.prism(v+[0.,0.,.02],[0.,0.,-.017],'hierroK')
 m.antes=m.counts()['tris'];interiores_ocultos(m)
 for g,t,p,uv in m.faces:
  a=uv[1]-uv[0];b=uv[2]-uv[0]
  assert abs(a[0]*b[1]-b[0]*a[1])>1.e-12 and len(set(map(tuple,p.round(5))))==len(p)
 if i>=3:reducir(m)
 return m
def unir(n):
 # Los ocho modelos ya validados reaparecen literalmente con las mismas huellas.
 root=Z/n
 cp.ext.PIEZAS20={'P14':NOMBRE};cp.ext.CENTROS20={'P14':np.zeros(3)};cp.ext.construir=crear
 cp.compilar(root/'extra')
 nuevo=read(root/'extra/piezas.json');base=read(Z/'piezas05/piezas.json')
 assert nuevo['bin']==base['bin']
 for pref,info in [(root/'extra',nuevo),(Z/'piezas05',base)]:
  for nombre,d in info['ficheros'].items():
   for carp,met in [('project/'+WORLD+'/hitos20','mlod'),('native/output','odol')]:
    p=carp+'/'+nombre+'.p3d'
    assert sha(grabar(root/p,(pref/p).read_bytes()))==d[met]
 a=dict(base,ficheros=base['ficheros']|nuevo['ficheros'],recursos=sorted(set(base['recursos'])|set(nuevo['recursos'])),anexo=nuevo['log'])
 save(root/'piezas.json',a)
 print(len(a['ficheros']),a['ficheros'][NOMBRE]['odol'])
if __name__=='__main__':unir(sys.argv[1])
