"""Relieve de situación y accesos al cuaderno a partir de las cotas nativas del mundo."""
from base16 import *
from PIL import Image
from html import escape
def relieve(caja,destino):
 m=read(T/caja/'Baltic-Entornos.json')
 a=np.load(T/'datos/alturas.npy',allow_pickle=False)
 assert code(a.tobytes())==m['terreno']['alturas']and a.shape==(2048,2048)
 # La fila cero es el norte. Alineación de las muestras con los centros del ráster de 1024 px.
 z=np.arange(1024)*2.
 x=z+1.
 h=a[np.ix_(z.astype(int),x.astype(int))]
 sea=h<=0
 plano=ndi.gaussian_filter(np.maximum(0,h),.8)
 gy,gx=np.gradient(plano)
 # Iluminación oblicua del noroeste y sombra de plataforma muy suave.
 sombra=np.clip((gx+gy)*.21,-.26,.19)
 u=np.array([-12.,-2.,-.05,0.,.1,2.4,6.,11.,22.,44.,81.,125.])
 c=np.array([[107,151,154],[134,178,177],[167,198,189],[187,213,201],[235,223,181],[219,215,169],[179,196,150],[141,173,136],[115,150,121],[93,128,104],[79,108,89],[71,96,79]])
 rgb=np.stack([np.interp(h,u,p)for p in c.T],axis=-1)
 linea=np.clip(np.abs((plano/5+.5)%1-.5)*7,0,1)
 brillo=np.where(sea,1,1+sombra-(1-linea)*.074*(plano>3))
 rgb=np.rint(np.clip(rgb*brillo[:,:,None],0,255)).astype('u1')
 b=io.BytesIO()
 Image.fromarray(rgb).save(b,'PNG',optimize=True)
 outdata(destino,b.getvalue())
 return code(b.getvalue())
def atlas(m,sitios):
 p=[];li=[]
 for i,(l,k)in enumerate(zip(sitios,m['oficios'],strict=True),1):
  x,_,z=k['centro']
  assert k['numero']==i and 0<x<12288 and 0<z<12288
  sitio=escape(l['pueblo'])
  l['xz']=[round(x,1),round(z,1)]
  p.append(f'<button style="left:{x/122.88:.6f}%;top:{100-z/122.88:.6f}%" title="{sitio}" aria-label="{i}. {sitio}">{i:02}</button>')
  li.append(f'<button><i>{i:02}</i><span>{sitio}</span><small>X {x:.0f} · Z {z:.0f}</small></button>')
 return f'''<details id="atlas">
<summary>Situar los 16 lugares en el mapa<span id="ficha"></span></summary>
<div class="resumen"><div class="relieve">
<img src="Accesos/Relieve.png" alt="Relieve de Baltic de 12,288 km de lado con el norte arriba">
<div class="cuadricula"></div><span class="norte">↑ N</span><span class="escala">2 km</span>
{''.join(p)}
</div><div class="guia">
<div class="atlas-titulo"><h2>Baltic a pie</h2><p>Elige un número o el nombre de la localidad para ir a sus fotos. El naranja marca el lugar seleccionado.</p></div>
<div class="leyenda">{''.join(li)}</div>
<p class="fuente">Relieve del terreno con cuadrícula de 2 km. Las coordenadas X y Z se miden en metros desde el extremo suroeste. El azul señala cotas a nivel del mar o inferiores. Los cauces elevados se consultan en el juego.</p>
</div></div></details>'''
if __name__=='__main__':print(relieve(sys.argv[1],OUT/'Accesos/Relieve.png'))
