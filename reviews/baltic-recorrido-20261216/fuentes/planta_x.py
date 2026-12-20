from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter
import sys,json,base64,os,zlib,struct
D=Path(os.environ['UNION_T'])
O=Path(os.environ['BALTIC_OUT'])/'outputs'
def palette(h,d,step,key):
 a=gaussian_filter(h,.81)
 dy,dx=np.gradient(a,step)
 # Luz del noroeste en coordenadas del mapa. Un intervalo por 20 cm.
 l=(.64*dx+.39*dy+.72)/np.sqrt(1+dx**2+dy**2)
 wet=d>.001
 v=np.clip((h+.08)*1.6,0,1)[:,:,None]
 b=np.array([209.,177.,131.])*(1.-v)+np.array([132.,147.,104.])*v
 water=np.clip(d*2.,0,1)[:,:,None]
 c=(1.-water)*np.array([135.,207.,199.])+water*np.array([28.,105.,134.])
 rgb=np.where(wet[:,:,None],c,b)
 gl=gaussian_filter(h,1.)
 lines=np.abs(np.remainder(gl+.1,.2)-.1)/np.clip(np.hypot(dx,dy)*step,.001,.20)
 iso=np.where(np.hypot(dx,dy)>.045,np.clip(1.-lines,0,1)*.19,0.)
 rgb=rgb*(.69+.45*l-iso)[:,:,None]
 b=np.clip(rgb,0,255).astype('u1')
 def chunk(k,data):return struct.pack('>I',len(data))+k+data+struct.pack('>I',zlib.crc32(k+data))
 png=b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>2I5B',b.shape[1],b.shape[0],8,2,0,0,0))+chunk(b'IDAT',zlib.compress(b''.join(b'\0'+v.tobytes()for v in b)))+chunk(b'IEND',b'')
 return 'data:image/png;base64,'+base64.b64encode(png).decode('ascii')
def generar(box):
 p=D/box/'forma';idx=json.loads((p/'perfiles.json').read_bytes())
 mapa=json.loads((p.parent/'Baltic-Recorrido.json').read_bytes())['mapa']
 for k,item in idx.items():
  g=np.load(p/(k+'.npz'))
  item['src']=palette(g['alt'],g['p'],item['step'],k)
  item['h']=base64.b64encode(np.stack([g['alt'],g['p']],2).__mul__(1000).round().astype('<i2').tobytes()).decode('ascii')
 page=(D/'planta_x.html').read_text('utf8').replace('__MAPA__',mapa[:8]).replace('__PLANOS__',json.dumps(idx,ensure_ascii=False))
 (O/'Baltic-Recorrido-Taludes.html').write_text(page,'utf8')
if __name__=='__main__':generar(sys.argv[1])
