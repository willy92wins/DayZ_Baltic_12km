from pathlib import Path
import numpy as np,sys,json,base64,os
D=Path(os.environ['UNION_T'])
O=Path(os.environ['BALTIC_OUT'])/'outputs'
read=lambda p:json.loads(p.read_bytes())
def write():
 a=D/'origen';h=np.load(D/'relieveY.npy')
 v=h-np.load(a/'W.npy')
 r=np.load(a/'rec.npz')
 def group(t):return t.reshape(1024,2,1024,2)
 def field(t):return base64.b64encode(t.tobytes()).decode()
 z=field(np.clip(np.round(group(h).mean((1,3))*10),-32766,32766).astype('<i2'))
 flags=field(group(((r['agua']>0)|(h<=0)).astype('u1')).max((1,3))+2*group((v!=0).astype('u1')).max((1,3)))
 keys=['CHN','MSH','CHS','CHO','OREV','ORET','MGAS','TOSX','LAGN','LAGE','LAGOR','LAGT','LAGA','VR1','VR2','TIGX']
 m=read(D/'acabado/forma/perfiles.json')
 areas=[dict(id=k,t=m[str(i)+'0']['title'],p=m[str(i)+'0']['center'],w=m[str(i)+'0']['width'],foto=k in read(D/'puntos.json'))for i,k in enumerate(keys)]
 hist=[dict(id=r['id'],t=r['title'],p=r['frames'][0]['target'][::2])for r in read(O/'Baltic-Natural-Fotos/indice.json')['items']]
 pack=read(O/'Baltic-Recorrido.json')
 assert np.count_nonzero(v)==pack['terreno']['alturas']
 title=pack['mapa'][:8]
 print(title,len(areas),len(hist),sum(r['foto']for r in areas))
 template=(D/'inventario_f.html').read_text('utf8')
 (O/'Baltic-Recorrido-Sectores.html').write_text(template.replace('__JSON__',json.dumps(dict(z=z,flags=flags,areas=areas,hist=hist),ensure_ascii=False,separators=(',',':'))).replace('__MAPA__',title),'utf8')
if __name__=='__main__':write()
