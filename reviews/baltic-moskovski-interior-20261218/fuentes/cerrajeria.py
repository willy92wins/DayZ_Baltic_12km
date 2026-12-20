"""Herrajes de hierro colado sobre soportes modelados. Patrón de calado de 1 bit."""
from materia import *
def forjar(t):
 d=t/'texturas';d.mkdir(parents=True,exist_ok=True)
 s=(1024,1024);mask=Image.new('L',s,0)
 g=ImageDraw.Draw(mask)
 def linea(pts,ancho):g.line(pts,fill=255,width=ancho,joint='curve')
 def aro(x,y,r,ancho):
  r+=ancho*.5
  g.ellipse([x-r,y-r,x+r,y+r],outline=255,width=ancho)
 def espiral(x,y,r,rot,sent,amp,ancho):
  w=np.linspace(0,amp,60)
  a=w*sent+rot;d=r*(1.-w/amp*.82)
  linea([(float(i),float(j))for i,j in zip(x+np.cos(a)*d,y+np.sin(a)*d)],ancho)
 linea([(i,629.-620*math.sqrt(max(0.,1.-(i/1018.)**2))) for i in np.linspace(0.,1018.,167)],22)
 linea([(0,14),(1008,14),(1008,636)],19)
 # Rosetón, trébol, tendriles y remaches. La sombra obedece a la viga y al arco reales.
 aro(862,144,122,16)
 for i in range(4):
  a=i*math.pi/2
  aro(862+58*math.cos(a),144+58*math.sin(a),40,10)
  linea([(862+v*math.cos(a+pi/4),144+v*math.sin(a+pi/4))for v in [0,122]],9)
 aro(862,144,14,16)
 espiral(647,91,83,-1.62,1,7.37,16)
 espiral(486,64,52,-1.57,-1,7.36,14)
 espiral(933,348,78,.07,1,6.99,14)
 aro(971,477,29,12);aro(344,32,20,11)
 linea([(501,15),(571,87),(602,11)],11)
 linea([(951,237),(977,271),(1011,276)],13)
 linea([(796,247),(905,247),(967,289)],10)
 for i in range(-256,1300,52):
  linea([(i,645),(i+208,853)],5)
  linea([(i,645),(i-208,853)],5)
 for i in range(5):
  x=202*i+6
  linea([(x,887),(x+202,1005)],13)
  linea([(x,1005),(x+202,887)],13)
  aro(x+101,945,12,16)
  aro(x,886,10,14)
 linea([(1,886),(1023,886)],14);linea([(0,1007),(1023,1007)],14)
 a=np.array(mask)
 r=np.random.default_rng(7551)
 noise=fractal(r,s,[(56,.63),(17,.49),(4,.32),(2,.24)])
 luz=(np.roll(a,3,axis=0).astype(F)-np.roll(a,-3,axis=0).astype(F))*.122
 c=mezcla(color([50,58,50]),color([126,76,45]),escalon(.82,1.56,noise))
 c=tono(c,noise*7.7-luz+r.normal(0,8.94,s))
 im=np.dstack((entero(c),a))
 Image.fromarray(im).save(d/'calado_ca.png',compress_level=2)
if __name__=='__main__':forjar(T/sys.argv[1])
