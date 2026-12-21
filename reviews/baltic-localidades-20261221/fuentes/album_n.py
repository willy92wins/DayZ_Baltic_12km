"""Álbum portátil. Empaqueta los JPG originales en una copia autónoma del diario de campo."""
from pathlib import Path
import base64,hashlib,sys,json
from visual_n import pagina

def huella(data):
 return hashlib.sha256(data).hexdigest()

def album(meta,leer):
 fotos=meta['fotos']
 assert list(fotos)==['V%02d'%i for i in range(1,79)]
 assert len({x['sector']for x in fotos.values()})==61 and len({x['sha256']for x in fotos.values()})==78
 base=pagina(fotos,meta['mapa'],False).decode('utf-8')
 html,js=base.split('<script>const entradas=',1)
 assert js.count('function actualizar(){')==1
 marcas=[]
 for k,d in fotos.items():
  ruta='Fotos/'+k+'.jpg'
  assert d['mapa']==meta['mapa'] and d['mundo']==meta['mundo'] and d['actual']and d['ruta']==ruta
  b=leer(k,d)
  assert huella(b)==d['sha256']and b[:2]==b'\xff\xd8'and b[-2:]==b'\xff\xd9'
  assert html.count('src="'+ruta+'"')==1 and html.count('href="'+ruta+'"')==2
  html=html.replace('src="'+ruta+'"','data-original="'+k+'"').replace('href="'+ruta+'"','href="#'+k+'"')
  marcas.append('<script type="application/octet-stream" id="jpg-'+k+'">'+base64.b64encode(b).decode('ascii')+'</script>')
 assert 'src="'not in html
 html=html.replace('Diario de campo','Álbum sin conexión').replace('Abre una foto para ampliarla y usa las flechas para recorrer la selección.','Usa las flechas para recorrer las fotos. Pulsa «Todas» para salir de una selección o «Original» para guardar una imagen.')
 inicio=r"""
for(const ficha of entradas){
 const k=ficha.id,meta=document.getElementById('jpg-'+k),tarjeta=document.getElementById(k)
 const raw=atob(meta.textContent),bytes=new Uint8Array(raw.length)
 for(let j=0;j<raw.length;j++)bytes[j]=raw.charCodeAt(j)
 const url=URL.createObjectURL(new Blob([bytes],{type:'image/jpeg'}))
 meta.remove()
 ficha.ruta=url
 tarjeta.querySelector('img').src=url
 tarjeta.querySelector('a.portada').href=url
 const a=tarjeta.querySelector('a[download]')
 a.href=url
 a.download=k+'.jpg'
 a.textContent=k+' · Original ↓'
 ficha.enlaces=a.outerHTML
}
"""
 js=js.replace('function actualizar(){',inicio+'function actualizar(){')
 return (html+''.join(marcas)+'<script>const entradas='+js).encode('utf-8')

def guardar(salida,destino):
 if destino.exists():
  assert destino.read_bytes()==salida
 else:
  with destino.open('xb')as f:f.write(salida)
 assert huella(destino.read_bytes())==huella(salida)
 print(destino.name,len(salida),huella(salida))

if __name__=='__main__':
 raiz=Path(sys.argv[1]).resolve(strict=True)
 meta=json.loads((raiz/'Fotografias.json').read_bytes())
 assert huella((raiz/'Galeria.html').read_bytes())==meta['galeria']
 guardar(album(meta,lambda k,d:(raiz/d['ruta']).read_bytes()),raiz/'Album.html')
