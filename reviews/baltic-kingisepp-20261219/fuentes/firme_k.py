"""Grava rodada con trama de borde, y losas reparadas de acera. Ambos sin cambiar las alturas."""
from pasta_k import *
from material_k import DIR,DIR_ANTES,compilar,aplicar,texto,convertir,IMG,CONV
from kingisepp import put,save,sha
DIM.update(camino=(2048,512),acera=(2048,2048))
def textura_senda(root):
 s=512,2048;d=root/'texturas'
 r=np.random.default_rng(74677)
 gra=r.standard_normal(s,dtype='f')
 x,y=ejes(s);x=x/2048;y=(y/511-.50)*4.58
 n=fractal(r,s,[(131,.59),(51,.49),(17,.38),(5,.33),(2.3,.28)])
 p=fractal(r,s,[(35,.54),(13,.55),(3,.43)])
 pol=ruido(r,s,2.1,2.2);ras=ruido(r,s,143,4)
 br=.084*np.sin(TAU*2*x)+.043*np.sin(TAU*3*x-.64)
 a=y+br+.051*n+.041*pol+.033*gra
 rr=np.abs(np.abs(a)-.778)
 rod=sm(.51,.11,rr+.084*p)
 pis=sm(.502,.088,np.abs(a+.157)+.136*n)
 taco=sm(.27,.12,rr)*sm(.34,.48,np.abs(((x*128+np.abs(rr)*3.2)%1)-.5))
 desgaste=sm(.42,-.8,p*.74+n*.46+.17*ras)
 hue=sm(1.98,1.10,abs(a)+n*.176+p*.124)
 tiz=sm(2.,2.52,pol+.53*gra+.54*n)
 color0=tin(color([110,94,71]),8*n+6.6*p+9*gra+8*pol+3*ras+24*tiz)
 c=tin(color0,4*pis-rod*(19-7*n)-14*taco-9*desgaste+12*sm(.16,.05,abs(rr-.22)))
 c=mix(c,tin(color([152,140,111]),12*pol+12*gra),sm(2.4,3.8,gra+pol+.32*p))
 a=sat(.30+.791*rod+.47*pis+.29*desgaste+.17*n+.087*gra)*hue
 a*=sm(.02,.203,.5-abs(y/4.58))
 alpha=(a>r.uniform(.12,.95,s)).astype('u1')*255
 assert np.mean(alpha>0)>.24 and not np.any(alpha[[0,-1]])
 png(np.dstack([entero(c),alpha]),d,'camino_ca')
def acera(root):
 s=2048,2048;r=np.random.default_rng(4530)
 x,y=ejes(s)
 g=fractal(r,s,[(240,.66),(82,.41),(23,.32),(11,.28)])
 ti=fractal(r,s,[(48,.49),(17,.38),(6,.39),(2,.41)])
 n=r.standard_normal(s,dtype='f')
 a=ruido(r,s,2.4)
 d,e,i,j=juntas(x+.59*a+.94*ti,y+1.02*g+.89*a,2048/14,2048/16,1)
 v=10.4*np.sin(i*12.7+j*3+np.cos(i+j*8))
 z=np.minimum(d,e)+.58*n+.33*a-7.5*sm(1.15,2.02,ti+.46*a)
 t=sm(1.1,4.,z)
 canto=sm(8.,3.,z)
 cra=rotura(s,741,43)
 moj=sm(.3,1.71,g+.33*ti+.29*n)
 c=tin(color([142,134,116]),5*g+12*a+9*n+v+13*ti+11*canto)
 c=mix(tin(color([64,58,43]),15*ti+15*n),c,t)
 c=tin(c,-52*cra-22*moj+21*sm(1.06,2.24,n+ti))
 a=1.41*t+.246*a+.181*ti+.101*n-.051*v-.48*canto-.88*cra
 emitir('acera',c,a,sat(.78+.083*ti-.18*moj),14+10*moj,root/'texturas')
def fabricar(root):
 d=root/'materiales';cfg=root/'texto'
 for p in (d,cfg):p.mkdir(exist_ok=True,parents=True)
 mat={};paa={};src={}
 for k in ('camino','acera'):
  if k=='camino':textura_senda(root)
  else:acera(root)
  for t in (['ca'] if k=='camino' else ['co','nohq','smdi','n','r']):
   a=root/'texturas'/(k+'_'+t+'.png')
   src[a.name]=sha(a)
   if t not in ('n','r'):paa[a.stem]=compilar(a,d)
  x=cfg/(k+'.rvmat');y=d/x.name
  cfg0=texto('calado'if k=='camino'else k).replace(DIR_ANTES.encode(),DIR.encode())
  for hallado,nuevo in [('color(1,1,1,1,AS)','color(0,1,1,1)'),('forcedDiffuse[]={0,0,0,0}','forcedDiffuse[]={0,0,0,1}')]:
   assert cfg0.count(hallado.encode())==1
   cfg0=cfg0.replace(hallado.encode(),nuevo.encode())
  if k=='camino':cfg0=cfg0.replace(b'specular[]={1,1,1,1}',b'specular[]={0.037,0.038,0.035,1}').replace(b'color(1,0.07,0.8,1,SMDI)',b'color(1,0.021,0.20,1,SMDI)')
  put(x,cfg0)
  if not y.is_file():convertir(x,y)
  assert y.read_bytes().startswith(b'\0raP')
  mat[k]=dict(cpp=sha(x),bin=sha(y))
 save(root/'materia.json',dict(paa=paa,mat=mat,src=src,ImageToPAA=sha(IMG),CfgConvert=sha(CONV)))
if __name__=='__main__':fabricar(Z/sys.argv[1])
