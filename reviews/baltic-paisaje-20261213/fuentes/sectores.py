from acta_cierre import *
from PIL import Image,ImageDraw,ImageFont
import numpy as np
from scipy import ndimage as nd
def sector():
 w=1560;size=1164;origin=(44,154)
 levels=np.load('definitivo.npy');masks=np.load('restricciones.npz')
 src=np.load(Path(os.environ['BALTIC_V0'])/'suelo.npy');wet=np.load('lamina15.npy',mmap_mode='r')[::4,::4]
 wet=wet.copy()
 for key in [16817939,16822599]:
  tri=np.load(Q/(str(key)+'.npy'))
  from contacto import lamina
  x0,z0=tri[:,:,::2].mean((0,1))
  y,x=np.mgrid[int(2047-z0/6)-13:int(2047-z0/6)+14,int(x0/6)-13:int(x0/6)+14]
  wet[y,x]=np.maximum(wet[y,x],lamina(tri,np.column_stack([x.ravel()*6.,12282.-6*y.ravel()])).reshape(x.shape))
 mass=(levels<np.maximum(wet,.75))
 delta=abs(levels-src)
 dy,dx=np.gradient(levels,.95)
 relief=nd.gaussian_filter(np.clip((-dx-dy)/(np.hypot(dx,dy)+2.5),-.7,.7),.68)
 t=nd.gaussian_filter(np.clip((levels-1)/49,0.,1.),1)
 backdrop=np.stack([211-61*t,216-53*t,188-66*t],axis=2)+relief[:,:,None]*53
 backdrop[mass]=np.array([107,163,172])
 backdrop[masks['firme']|masks['tren']]=[102,114,100]
 backdrop[delta>0]=[228,158,78]
 backdrop[nd.maximum_filter(delta,2)>.5]=[175,66,34]
 pap='#f5f4ed';dark='#153c37';accent='#365f55'
 panel=Image.new('RGB',(w,1390),pap)
 surface=Image.fromarray(np.ascontiguousarray(backdrop,dtype='u1')).resize((size,size),Image.Resampling.LANCZOS)
 panel.paste(surface,origin)
 draw=ImageDraw.Draw(panel)
 def font(px,bold=False):return ImageFont.truetype('C:/Windows/Fonts/'+('segoeuib.ttf' if bold else 'segoeui.ttf'),px)
 def text(x,y,val,px=21,ink=dark,bold=False):
  draw.text((x,y),val,font=font(px,bold),fill=ink)
 text(44,23,'BALTIC     /     TERRENO       •       13 DIC 2026',18,accent,True)
 text(42,57,'Cambios de relieve por sectores',43,dark,True)
 text(1070,68,'N ↑     12,288 × 12,288 km',24,accent,True)
 def pos(x,z):return (origin[0]+x/12282.*size,origin[1]+(12282.-z)/12282.*size)
 for i in [683,1366]:
  d=i*size/2047
  draw.line([(44+d,154),(44+d,154+size)],fill=pap,width=3)
  draw.line([(44,154+d),(44+size,154+d)],fill=pap,width=3)
 for row in read('pendientes.json')['localizaciones']:
  x,y=pos(row['x'],row['z']);draw.ellipse((x-3,y-3,x+3,y+3),outline='#46356c',width=2)
 for tag,x,z in [('Pliussa',2017,5135),('Tosna',10053,8595)]:
  x,y=pos(x,z);draw.ellipse((x-9,y-9,x+9,y+9),fill='#fdfcf2',outline=dark,width=4)
  draw.rounded_rectangle((x+12,y-17,x+107,y+17),5,fill=dark);text(x+21,y-15,tag,20,pap,True)
 sx=1239
 text(sx,153,'VÉRTICES MODIFICADOS',18,accent,True)
 text(sx,179,'179.457',45,dark,True)
 text(sx,259,'CELDAS DE MÁS DE 35°',18,accent,True)
 text(sx,284,'941 → 678',39,dark,True)
 for i,rec in enumerate(read('medidas_final.json')['sectores']):
  r,c=divmod(i,3);x=44+c*size/3+13;y=154+r*size/3+13
  label=rec['zona']
  draw.rounded_rectangle((x,y,x+161,y+38),5,fill=pap)
  text(x+10,y+4,f'{i+1}  {label}',20,dark,True)
  yp=387+i*53
  text(sx,yp,f'{i+1}  {label}',21,dark,True)
  text(sx+174,yp,fmt(rec['nodos']),21,accent)
  draw.line([(sx,yp+39),(1512,yp+39)],fill='#cbd1c4',width=1)
 text(sx,859,'LEYENDA',18,accent,True)
 for j,(color,caption)in enumerate([('#e49e4e','Hasta 0,50 m'),('#af4222','Más de 0,50 m'),('#6ba3ac','Agua de referencia'),('#667264','Firme o vía'),('#46356c','Corte sin muestra')]):
  y=908+j*44
  if j==4:draw.ellipse((sx+1,y+3,sx+17,y+19),outline=color,width=3)
  else:draw.rounded_rectangle((sx,y+2,sx+19,y+20),3,fill=color)
  text(sx+34,y-4,caption,20)
 for j,line in enumerate(['Los círculos indican cortes','del trazado histórico sin','agua en la franja de 30 m.','Los 116 ya estaban secos','en la comparación inicial.','Pueden solaparse a esta','escala.']):
  text(sx,1140+j*26,line,18,accent)
 text(44,1336,'Diferencia absoluta de cota respecto a 947b8d98. Agua de referencia con láminas locales y mar a 0,75 m. Norte arriba.',19,accent)
 panel.save(A/'Baltic-Sectores.png')
if __name__=='__main__':sector()
