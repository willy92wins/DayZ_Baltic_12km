"""Catorce paquetes para modelado y una página local con los archivos y cuatro vistas de cada solar."""
import base64,io,json,sys,zipfile,hashlib
from pathlib import Path
from reparto_n import archivo,REFS,VIEJOS,presente,sha
from taller_n import bloque,CLAVE
from plantillas_ui_n import PAGINA
MUNDO='85adc5da7b00f5cea52c055453811e816e6771bdcb8722fab790daf13fb585ef'
def dump(d):return json.dumps(d,ensure_ascii=False,separators=(',',':'),allow_nan=False)
def pagina(fichas,datos=b'',rangos=None):
 s=PAGINA
 for k,v in [('__DATOS__',fichas),('__ARCHIVO__',base64.b64encode(datos).decode()),('__RANGOS__',rangos or {})]:
  assert s.count(k)==1
  s=s.replace(k,dump(v).replace('</','<\\/'))
 return s.encode()
def crear(reparto,escenas,salida):
 datos=reparto.read_bytes();assert sha(datos)==CLAVE
 fichas={};pack={};offsets={};pruebas={}
 lista=['Baltic   /   Referencias de trabajo','',
 'Este lote añade a cada encargo una plantilla de Blender 5.1.1 en metros. Se conservan las fichas y los planos originales. Dentro de cada ZIP, abre Abrir.html para leer el encargo y el archivo .blend para trabajar.',
 'En Blender selecciona la colección 00 · Modelar aquí. Usa el teclado numérico 0 para entrar en cámara. Los fotogramas 1, 2, 3 y 4 activan las vistas del barrio, la planta y las dos llegadas. Amplía el texto de uso y el encargo en el editor de texto de Blender.',
 'El centro de proyecto está en 0, 0, 0. Blender utiliza Z vertical. Cada punto en (X, Y, Z) de Blender corresponde a (X, Z, Y) en los ejes locales de las fichas. Esta relación sirve para medir las posiciones. Comprueba los ejes y el sentido de las normales en el exportador que utilices.',
 'El eje de cada barra de cobre marca el límite del volumen. En las puertas, el ancho se mide a eje de las marcas verdes. El jalón mide 1,80 m. Respeta las luces del encargo por dentro del marco definitivo. El alzado de referencia es ilustrativo.',
 'Los volúmenes del entorno y las copas indican escala y situación. Las marcas de agua son la proyección en planta. Exporta únicamente la pieza creada, sin las referencias, el suelo de trabajo ni las cámaras.',
 'El WRP de referencia es '+MUNDO+'. El encargo y el contacto mantienen sus coordenadas locales anteriores, verificadas tras el ajuste del río. El inventario liga las dos revisiones.',
 'Gátchina, Luga y Nóvgorod ya están en curso. Los otros once encargos son nuevos. Para empezar se proponen Tosno, Kronstadt y Peterhof.','']
 with zipfile.ZipFile(io.BytesIO(datos))as z:
  ind={e['ref']:e for e in json.loads(z.read('Archivos.json'))['encargos']}
  assert set(ind)==set(REFS)
  pack['Lista.csv']=z.read('Lista.csv')
  for ix,k in enumerate(REFS):
   def carga(s):
    return json.loads((escenas/(k+'-'+s+'.json')).read_bytes())
   f=ind[k];nombre=f['ruta'];previo=z.read(nombre);assert sha(previo)==f['sha256']
   rev=carga('revision');inv=carga('inventario');med=carga('mediciones')
   assert rev['visual_assessment']['status']=='accepted' and not rev['open_defects']
   assert inv['scene']=='Baltic · '+k and not inv['dirty']and not inv['budget_uncertainties']
   assert all(o['finite_coordinates'] for o in inv['objects'])
   doc=json.loads((escenas.parent/'terrenos'/(k+'.json')).read_bytes())
   assert doc['mundo']==MUNDO and doc['kit']==f['sha256'] and doc['obj']==f['pasos']
   bl=(escenas/(k+'.blend')).read_bytes()
   assert sha(bl)==med['sha']==rev['artifact']['sha256']==inv['saved_file_sha256']
   assert med['max_error']<.00001
   with zipfile.ZipFile(io.BytesIO(previo))as inner:
    piezas={n:inner.read(n)for n in inner.namelist()}
    assert all(n.startswith(k+'/') for n in piezas)
   assert sha(piezas[k+'/Solar.obj'])==f['solar']and sha(piezas[k+'/Uniones/'+k+'.obj'])==f['pasos']
   item=k+'/'+k+'.blend'
   piezas[item]=bl
   piezas[k+'/Plantilla.txt']=('\r\n'.join(lista)).encode('utf-8-sig')
   pack[nombre]=archivo(piezas,True)
   with zipfile.ZipFile(io.BytesIO(pack[nombre]))as inner:
    offsets[k]=bloque(inner,pack[nombre],item)
   mini=carga('previas')
   assert mini['sha']==rev['artifact']['sha256'] and len(mini['vistas'])==4 and mini['control']==med['control']
   vistas=[]
   for n,v in enumerate(rev['views'],1):
    assert v['inspected']and v['id']==k+'-'+str(n)and v['artifact_sha256']==sha(bl)
    assert v['path']==v['id']+'.png'
    m=mini['vistas'][n-1]
    assert m['path']==v['id']+'.jpg'and m['camera']==v['camera']and m['artifact_sha256']==sha(bl)
    assert sha((escenas/v['path']).read_bytes())==v['sha256']
    pt='Vistas/'+m['path'];pack[pt]=(escenas/m['path']).read_bytes()
    assert sha(pack[pt])==m['sha256']
    vistas.append(dict(texto=v['observation'],ruta=pt))
   assert len(vistas)==4
   q=doc['referencia'];etapa=['Primera tanda','Segunda tanda','Tercera tanda','Piezas de exterior'][min(3,ix//3)]
   if k in VIEJOS:etapa='En curso'
   uso='Usa las dos superficies verdes para resolver el encuentro de la calle y el suelo interior dentro de la huella.'
   if k=='AL01':uso='Deja 1,30 m entre los dos grupos de colmenas. El paso verde sigue la tierra natural. Los extremos del paso comparten el mismo nivel que el terreno.'
   if k=='GR01':uso='Reserva 3,20 m de luz de un lado al otro. La tabla central mide 7,20 m y cada transición ocupa 1,40 m. El indicador va al borde.'
   if k=='KR01':uso='La cota de plaza baja 42,5 cm en el centro de la entrada. Reserva los 5,40 m de rampa dentro del edificio. La llegada trasera necesita otros 3,10 m.'
   pasos=[dict(nombre=r['nombre'],luz=r['luz'],apoyo=r['largo'])for r in doc['contactos']]
   fichas[k]=dict(lugar=f['lugar'],nombre=f['nombre'],fase=etapa,ruta=nombre,vistas=vistas,dim=q['medidas'],uso=uso,pasos=pasos)
   pruebas[k]=dict(original=f['sha256'],paquete=sha(pack[nombre]),blend=sha(bl),guia=f['pasos'],version=inv['blender_version'],
     triangulos_referencia=inv['evaluated_triangles'],vistas=[x['sha256']for x in mini['vistas']],error_terreno=doc['terreno']['error'])
 pack['Abrir.html']=pagina(fichas)
 pack['Plantillas.txt']=('\r\n'.join(lista)).encode('utf-8-sig')
 acta=dict(mundo=MUNDO,reparto=CLAVE,plantillas=pruebas)
 pack['Referencias.json']=dump(acta).encode()
 final=archivo(pack,True);rangos={}
 with zipfile.ZipFile(io.BytesIO(final))as z:
  assert z.testzip()==None
  for n,s in pack.items():rangos[n]=bloque(z,final,n)
  for k,o in offsets.items():
   t=rangos[ind[k]['ruta']][0];rangos[k]=[t+o[0],t+o[1]]
   assert sha(final[slice(*rangos[k])])==pruebas[k]['blend']
 vista=pagina(fichas,final,rangos)
 m=dict(acta,archivo=sha(final),html=sha(vista),bytes=len(final),elementos=len(pack))
 for n,b in [('Baltic-Plantillas.zip',final),('Plantillas.html',vista),('Plantillas.json',dump(m).encode())]:
  presente(salida/n,b)
  print(n,sha(b),len(b))
 print('14 plantillas · 56 vistas · 11 encargos nuevos · 3 en curso')
if __name__=='__main__':crear(*(Path(v).resolve()for v in sys.argv[1:]))
