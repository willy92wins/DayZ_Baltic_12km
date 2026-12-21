from materia import *
import json,shutil,hashlib,zipfile
from PIL import Image
def pack(dest):
 q=json.loads((OUT/'Verificacion.json').read_text());ls=q['levels']
 assert len(q['camaras'])==2 and q['editable']['guias_ocultas'] and not q['uv']['degeneradas'] and not q['galeria_auxiliar']['caras_visuales_en_caja']
 assert len(q['doors'])==48
 mat='\n'.join(f"| {k} | {routes(k)[0]} | {routes(k)[1]} |" for k in roles)
 niveles='\n'.join(f"| {z['res']:.3g} | {z['vertices']} | {z['faces']} | {z['triangles']} | {z['sections']} |" for z in ls)
 cam='\n'.join(f"| {m['nombre']} | {', '.join(format(v,'.5f') for v in m['local_XYZ'])} | {', '.join(format(v,'.3f')for v in m['objetivo_XYZ'])} |"for m in q['camaras'])
 md=f"""# KR01 · Estación de salvamento marítimo de Kronstadt

El puesto de tierra comunica la plaza con el patio de redes. El soportal protege el inicio de la rampa y la sala de aparejos ocupa la crujía de estribor. Una escala exterior en dos tramos sube a la caseta de vigilancia a través de la balconada.

## Implantación y accesos

Clase **Land_BLT_Once_KR01**, derivada de HouseNoDestruct. Prefijo y CfgPatches **blt_once_kr01**. Dependencias de configuración **DZ_Data**, **DZ_Structures**. El PBO de desarrollo está en @blt_once_kr01/Addons/.

Centro del suelo terminado en (0,0,0). Ficha y ODOL usan X, Y vertical, Z. La fachada mira hacia −Z. Un punto (x,y,z) de Blender corresponde a (x,z,y) de ficha. Envolvente del ODOL desde (−7,940, −0,780, −5,000) hasta (7,980, 11,600, 5,000). Planta total 15,92 × 10,00 m. Bounding_center ODOL {q['bounding_center']}. Centro mundial de diseño (7021,000, 2,770, 10511,000), giro horario +9°.

| Acceso | Centro exterior local X/Y/Z | Y de jamba X− / X+ | Luz | Desarrollo |
|---|---|---|---:|---:|
| Plaza | 1,500 / −0,42521 / −5,000 | −0,39628 / −0,45415 | 2,20 m | 5,40 m |
| Servicio | −3,000 / −0,22540 / 5,000 | −0,19258 / −0,25823 | 1,75 m | 3,10 m |

Cada tablero se construyó con los perfiles transversales de la plantilla y termina en la solera plana. Se verificaron 48 coordenadas en el Roadway del ODOL dentro del PBO, con error máximo de {max(x['error']for x in q['doors'])*1000:.6f} mm. El recorrido plaza–patio se sometió a {q['pasos_muestreados']} posiciones con cinco desplazamientos horizontales y cuatro alturas del cuerpo. El control negativo dentro del muro trasero fue detectado. La prueba incluye {q['cuerpos_convexos']} convexos de Geometry. El corredor auxiliar bajo el secadero tiene una comprobación independiente contra las caras visibles del nivel de máximo detalle en el rango X 0,80 a 2,40 m, Y 0,25 a 2,10 m, Z 4,22 a 4,59 m.

| Cámara de integración a 1,55 m del Roadway | Ojo local X/Y/Z | Objetivo X/Y/Z |
|---|---|---|
{cam}

## Referencia y aspecto

Referencia original de image_gen en Referencias/KR01.png. La petición describe cuatro fotos de una misma estación civil abandonada del Báltico, desde la plaza, el patio, el taller y el aro de señalización. Conservamos la cabina acristalada roja sobre caballetes con cruces de San Andrés, la persiana reparada, la galería de secado y el aro con cartel cirílico. Incorporamos gabinetes, un receptor, una mordaza, boyarines y cabos enrollados. La trama de las redes cuelga de un cable continuo y se recoge fuera de la puerta. Las cuatro capturas se renderizaron con Cycles en CPU a 1440 × 810. El estudio y la plantilla están excluidos de la exportación.

## Materiales

Las rutas DZ resuelven a la instalación local. Las texturas propias y las definiciones de los materiales están en Fuente/blt_once_kr01. Se usan el CO vanilla y, donde está disponible, su NOHQ de la misma familia en el shader Super. La persiana usa su par vanilla CO/RVMAT. La piedra repite cada 2,3 m, el tejado cada 3,4 m y el entablado interior cada 2,4 m. La placa utiliza las UV exclusivas de su marco completo.

| Superficie | Textura | Material |
|---|---|---|
{mat}

La copia portátil del .blend abre con materiales procedurales originales en las siete superficies de catálogo. Los PNG de Bohemia decodificados para las capturas quedan fuera del paquete. Para reproducir las fotos con el juego instalado, extrae el ZIP en una carpeta llamada Entregar dentro de una caja privada. Define DAYZ_PROJECT (carpeta con DZ), DAYZ_READERS (lectores ODOL/P3D y lzo_decompress.py) y DAYZ_TOOLS cuando estén en otra ruta. Con Python, Pillow y NumPy ejecuta Construccion/vanilla_local.py. Con KR01_VANILLA=1 ejecuta Construccion/blender.ps1 pasando -Archivo con la ruta absoluta de Modelo/KR01.blend y -Script con la de Construccion/editable.py. La iluminación, cámaras, UV y geometría están en la escena.

## Reconstrucción y comprobación

Para reconstruir desde la plantilla virgen, deja su copia en plantilla.blend al lado de Entregar. Ejecuta materia.py con el Python de proyecto, después blender.ps1 y juego.py desde Construccion. La primera herramienta genera el arte original, materiales y caché local. La segunda monta y fotografía la estación con tres hilos de CPU. La tercera produce el MLOD desde las mismas piezas y compila con Binarize, CfgConvert y FileBank de DayZ Tools. recorridos.py y auditar.py verifican los pasos, controles geométricos, UV y archivo de juego. comprobar_blend.py se ejecuta mediante el lanzador de Blender. La biblioteca compartida de lectura y escritura es externa.

| Resolución ODOL | Vértices | Caras | Triángulos | Secciones |
|---:|---:|---:|---:|---:|
{niveles}

PBO leído y prefijo verificado. Config.bin releído con CfgConvert. ODOL **56**, MLOD y PBO con SHA registrados en Verificacion.json. Geometry contiene autocenter=0, class=house y map=house. Las inspecciones de UV y volumen de sombra se ejecutaron sobre el MLOD releído. El volumen clásico 10000 tiene {q['sombra']['triangulos_fuente']} triángulos cerrados y orientados por parejas de aristas. Esta versión de Binarize lo elimina como nivel independiente al compilar ODOL 56. Los visuales permiten proyectar sombra. La comprobación de sombra y circulación con personaje en DayZ, instalación en el mundo y malla de navegación corresponden a integración.
"""
 (OUT/'Ficha.md').write_text(md,encoding='utf-8')
 allowed={'materia.py','estacion.py','juego.py','recorridos.py','taller.py','blender.ps1','editable.py','vanilla_local.py','comprobar_blend.py','auditar.py','empaquetar.py','perfil_umbrales.json'}
 files=[p for p in OUT.rglob('*') if p.is_file()and '__pycache__' not in p.parts and (p.parent!=HERE or p.name in allowed) and not p.name.endswith('.blend1')]
 assert set(allowed)=={p.name for p in files if p.parent==HERE}
 for p in (OUT/'Capturas').glob('*.jpg'):
  with Image.open(p)as im:assert im.size==(1440,810);im.verify()
 assert len(list((OUT/'Capturas').glob('*.jpg')))==4 and (OUT/'Referencias/KR01.png').is_file()
 dest.parent.mkdir(parents=True,exist_ok=True)
 temp=BOX/'blt_once_kr01.zip'
 with zipfile.ZipFile(temp,'w',zipfile.ZIP_DEFLATED,compresslevel=5)as z:
  for p in sorted(files):z.write(p,p.relative_to(OUT).as_posix())
 with zipfile.ZipFile(temp)as z:
  assert z.testzip() is None
  assert len(z.namelist())==len(set(z.namelist()))==len(files)
  for p in files:assert p.read_bytes()==z.read(p.relative_to(OUT).as_posix())
 shutil.copyfile(temp,dest);assert temp.read_bytes()==dest.read_bytes()
 print(len(files),dest.stat().st_size,hashlib.sha256(dest.read_bytes()).hexdigest())
if __name__=='__main__':pack(Path(sys.argv[1]).resolve())


