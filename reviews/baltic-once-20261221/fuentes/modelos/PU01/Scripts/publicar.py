from pathlib import Path
import hashlib,json,sys,zipfile
from PIL import Image
from materials import R,NAME,paths,surfaces
from palette import GLASS

def main(output):
    report=json.loads((R/'qa/verificacion.json').read_text('utf8'))
    assert 'paridad' in report and (R/'Cache/reapertura.log').is_file()
    reopening=(R/'Cache/reapertura.log').read_bytes().decode('utf-8-sig',errors='ignore').replace('\x00','')
    assert 'mallas, recursos y cuatro' in reopening
    files=sorted((R/'Capturas').glob('*.jpg'))
    assert len(files)==4
    for path in files:
        with Image.open(path) as im:assert im.size==(1440,810);im.verify()
    sha=lambda data:hashlib.sha256(data).hexdigest()
    actual=sha((R/('@'+NAME)/'Addons'/(NAME+'.pbo')).read_bytes())
    assert actual==report['PBO_SHA256']
    vanilla={n:paths[n] for n in surfaces};vanilla['glass']=GLASS+'_ca.paa'
    (R/'Scripts/vanilla.json').write_text(json.dumps(vanilla,indent=2),'utf8')
    levels='\n'.join('| {resolution:g} | {triangles} | {vertices} | {components} |'.format(**row) for row in report['lods'])
    document=f"""# PU01 · Liceo de las afueras de Pushkin

El porche lleva del jardín escolar al guardarropa y al corredor que sale al patio. Al oeste, la escalera de 21 peldaños sube al rellano de ventanas. La biblioteca ocupa la crujía contigua y el ala oriental contiene el aula abierta. Arriba hay una segunda aula junto al rellano. La altura entre plantas es 3,60 m.

La lámina original de cuatro vistas inspiró el pabellón transversal con hastial de ladrillo reparado, el porche de pino, los ventanales altos y el ejercicio de geometría en un aula con linóleo escolar gastado. La bancada conserva cuadernos y una silla apartada. Las capturas proceden de cuatro cámaras de Blender en el editable. Las luces, el terreno de fotografía y las guías de implantación pertenecen a colecciones independientes.

## Colocación y accesos

Clase `Land_BLT_Once_PU01` de `HouseNoDestruct`. Prefijo, fichero principal y CfgPatches `blt_once_pu01`. Dependencias de configuración DZ_Data, DZ_Structures, DZ_Structures_Furniture y DZ_Surfaces. El origen coincide con el centro de planta, el eje Y vertical y la fachada mira hacia −Z. El giro de plantilla es −6° y el centro mundial (8867,000 / 2,490 / 8993,000).

El visual mide 23,60 × 12,00 m desde −0,40 hasta +10,70 m. Centro de caja ODOL {report['bounding_center']}. La siguiente tabla da las coordenadas del eje de cada rampa tras compensar ese centro, medidas a 0,2 mm hacia el interior.

| Acceso | Local X / Y / Z | Luz | Contacto mundial X / Y / Z |
|---|---|---|---|
| Plaza | 0 / {report['entradas'][0]['y']:.5f} / −6 | 2,45 m | 8867,627 / 2,337 / 8987,033 |
| Servicio | 6 / {report['entradas'][1]['y']:.5f} / 6 | 2,20 m | 8872,340 / 2,224 / 8999,594 |

El vestíbulo comunica las rampas de 2,00 y 3,30 m. Se probaron trazas de puerta a puerta contra Geometry, alturas de Roadway a lo largo del corredor y la rampa de escalera y la luz de las dos puertas contra Geometry, ViewGeometry y FireGeometry. El despliegue y la confirmación en juego corresponden al integrador.

| Encuadre en juego | Ojo X / Y / Z | Objetivo X / Y / Z |
|---|---|---|
| Vestíbulo | 0 / 1,55 / −2,61 | 0 / 1,42 / 2,28 |
| Escalera | −10,12 / 1,55 / 3,43 | −10,05 / 3,79 / −4,23 |
| Aula superior | 2,15 / 5,15 / 2,10 | 8,30 / 4,85 / −1,30 |

## Material y geometría compilada

Los materiales originales incluyen la placa del liceo, la lección de geometría, los libros y el esmalte. El linóleo escolar y los peldaños usan los acabados de DayZ. La cara inferior del forjado lleva yeso y los cantos hormigón. El enfoscado HouseBT, sillería, madera, ladrillo, vidrio, hormigón y cubierta referencian texturas instaladas de DayZ. Las rutas de color están en `Scripts/vanilla.json`. En el PBO, el tono de cal y la humedad de la piedra emplean variantes del material. La UV está en metros salvo la placa y la pizarra.

| Resolución ODOL | Triángulos | Vértices | Componentes |
|---:|---:|---:|---:|
{levels}

Verificación de archivo realizada sobre el PBO nativo con ODOL 56 y config.bin. Comparación de triángulos del MLOD reabierto con todas las resoluciones presentes en ODOL. Variante de lectura M4 del flujo de posiciones seleccionada para este archivo: {report['decodificacion_vertices']}. Resultados por resolución, materiales, centro de caja y entradas en `qa/verificacion.json`. ShadowVolume 10000 presente en fuente y omitido por esta compilación. PBO SHA256 `{actual}`.

## Reconstrucción

Para abrir el editable texturizado, extraer el ZIP y ejecutar `Scripts/Preparar-vista.ps1 -DayZProjects <raíz que contiene dz>`. El script recupera las vistas previas de las texturas vanilla desde la instalación local. Después abrir `Modelo/PU01.blend`.

Para regenerar la pieza se necesita Python con Pillow y NumPy, la biblioteca py3d del Knowledge Pack, el lector ODOL 56 del proyecto y las herramientas nativas de DayZ. Configurar DAYZ_PROJECTS, PU01_PY3D y PU01_ODOL con las rutas locales de esos tres árboles. Asignar TMP y TEMP a la caja y ejecutar, por orden, `Scripts/materials.py`, `Scripts/export.py` y `Scripts/check.py`. Para reconstruir el editable de cero, invocar `Scripts/blender.ps1 -Template <copia limpia de PU01.blend de la plantilla original>`. Este lanzador aísla los recursos de Blender y usa CPU con tres hilos."""
    (R/'Ficha.md').write_text(document,'utf8')
    paths_to_pack=[R/'Ficha.md',R/'qa/verificacion.json']
    for folder in ('Referencias','Capturas','Modelo','Arte','Fuente/'+NAME,'@'+NAME,'Scripts'):
        for path in (R/folder).rglob('*'):
            if path.is_file() and '__pycache__' not in path.parts and path.name!='probe.py':
                paths_to_pack.append(path)
    assert len(paths_to_pack)==len(set(paths_to_pack))
    output=output.resolve();assert output.name==NAME+'.zip'
    output.parent.mkdir(exist_ok=True,parents=True)
    with zipfile.ZipFile(output,'w',zipfile.ZIP_DEFLATED,compresslevel=5) as z:
        for p in paths_to_pack:z.write(p,p.relative_to(R).as_posix())
    with zipfile.ZipFile(output) as z:
        assert not z.testzip() and len(set(z.namelist()))==len(paths_to_pack)
        for p in paths_to_pack:assert sha(z.read(p.relative_to(R).as_posix()))==sha(p.read_bytes())
    print(output,len(paths_to_pack),output.stat().st_size,sha(output.read_bytes()),flush=True)

if __name__=='__main__':main(Path(sys.argv[1]))
