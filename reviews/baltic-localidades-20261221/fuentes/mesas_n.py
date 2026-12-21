"""Planos por destino a escala de patio. La línea blanca documenta la llegada dibujada en el plano de sectores."""
from lectura_n import *
def grupo(i):return list(PIEZAS)[(i-1)*6:i*6]
def patio(i,et='dest',defs=None):
 ks=grupo(i);ll=450;m=3
 im=Image.new('RGB',(m*ll,math.ceil(len(ks)/m)*ll))
 for j,k in enumerate(ks):
  if not (DATO/(k+'.json')).exists():continue
  ran=50 if k not in ('P23','P04')else 35
  p=dibujo(k,ll,ran,**(defs(k) if defs else {}))
  if not defs:
   pt=(np.asarray(PIEZAS[k]['tramo'])-O[k])*((ll-32)/(2*ran))*[1,-1]+ll/2
   dd=ImageDraw.Draw(p)
   if len(pt)>1:dd.line([tuple(a)for a in pt],fill='#834839',width=4);dd.line([tuple(a)for a in pt],fill='#ffffff',width=2)
   dd.ellipse((ll//2-5,ll//2-5,ll//2+5,ll//2+5),fill='#ba5341')
  im.paste(p,((j%m)*ll,(j//m)*ll))
 im.save(T/'bocetos'/(et+str(i)+'.png'))
if __name__=='__main__':
 for i in sys.argv[1:]:patio(int(i))
