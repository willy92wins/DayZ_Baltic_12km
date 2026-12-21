from pathlib import Path
import json,sys,zipfile,hashlib
from PIL import Image
R=Path(__file__).resolve().parents[1]
NAME='blt_once_to01'
def sha(blob):return hashlib.sha256(blob).hexdigest()
def deliver(dest):
    v=json.loads((R/'qa/verificacion.json').read_text(encoding='utf8'))
    assert sha((R/('@'+NAME)/'Addons'/(NAME+'.pbo')).read_bytes())==v['PBO_SHA256']
    def xyz(a):return ' / '.join('%.4f'%q for q in a)
    lods=v['lods'];info=f"""# TO01 · Dispensario ferroviario de Tosno

La banda de pavés identifica la sala de curas desde la plaza. Bajo la marquesina se entra al vestíbulo. El mostrador deja libre un giro hacia la salida del patio de suministros. Junto al testero oriental, veinte peldaños llevan al archivo parcial. La segunda consulta tiene entrada propia desde la espera. La camilla, el lavamanos con sifón, el botiquín, el radiador y el carro ocupan el ala occidental.

## Colocación

Clase **Land_BLT_Once_TO01**, base HouseNoDestruct. Prefijo y CfgPatches **blt_once_to01**. Dependencias declaradas DZ_Data, DZ_Structures, DZ_Structures_Furniture y DZ_Surfaces. Modelo e instalación de desarrollo en las carpetas Fuente y @blt_once_to01.

El centro del piso terminado es (0,0,0), fachada al −Z local, Y vertical. En Blender se intercambian profundidad y altura. Centro de proyecto en el mapa (10157,000 / 3,840 / 7878,000), giro 36° desde el norte. Bounding center ODOL **{xyz(v['bounding_center'])}**. Extremos reales X/Y/Z **{xyz(v['bounds'][0])}** a **{xyz(v['bounds'][1])}**. Huella 18,85 × 12,00 m, del zócalo a −0,37 m hasta el sombrerete a +7,88 m.

| Contacto | Eje local X/Y/Z sobre Roadway | Luz | Contacto mundial de la ficha X/Y/Z |
|---|---|---|---|
| Plaza | −1,000 / {v['entradas'][0]['y']:.5f} / −6,000 | 2,10 m | 10152,664 / 3,776 / 7873,734 |
| Servicio | +4,000 / {v['entradas'][1]['y']:.5f} / +6,000 | 1,80 m | 10163,763 / 3,674 / 7880,503 |

Las rampas siguen las 64 muestras de las guías de entrada de la plantilla. El paso llega suavemente a cota 0 a los 0,80 y 2,05 m. Los extremos de las jambas admiten el desnivel transversal real. Las hojas se abren junto a las paredes y conservan la luz.

## Cámaras sobre el suelo interior

| Motivo | Ojo local X/Y/Z | Objetivo local X/Y/Z |
|---|---|---|
| Cruce del vestíbulo | −1,00 / 1,55 / −2,61 | 1,78 / 1,22 / 0,55 |
| Sala de curas | −3,65 / 1,55 / −0,08 | −7,68 / 1,41 / −2,16 |

## Modelo y materiales

La lámina original de Referencias recoge la banda de pavés, las tres ventanas del archivo, la chapa sobre los pilares desiguales y la placa esmaltada. Las cuatro fotografías de Capturas son renders Cycles a 1440 × 810. El suelo exterior de fotografía, luces, cámaras y guías de la plantilla quedan fuera del P3D. El archivo conserva la colección editable «00 · Modelar aquí».

La instalación local suministra el enfoscado, solado diagonal, azulejo azul, acero esmaltado, parqué, tarima, cristal, chapa, hormigón y ladrillo. Las rutas exactas de color aparecen en qa/verificacion.json y Scripts/materiales-vanilla.json. El zócalo húmedo, pavés, esmalte de la placa, tapicería y pequeños acabados son originales. La placa dice «ТОСНО · ЖЕЛЕЗНАЯ ДОРОГА / МЕДПУНКТ». El lavabo, desagüe, lámparas, collarines, excoriaciones del revoco, cristales, goterones y tableros están modelados.

Para abrir el .blend con las texturas instaladas, ejecutar **Scripts/Preparar-vista.ps1** tras extraer el ZIP y abrir **Modelo/TO01.blend**. El script convierte en Cache las texturas locales necesarias. Acepta los parámetros DayZProjects y DayZTools. Los originales propios se resuelven desde Arte. No hay texturas DZ de terceros en el paquete.

## Verificación offline

* Geometría visual compilada de {lods[0]['triangles']} / {lods[1]['triangles']} / {lods[2]['triangles']} triángulos. Orden de LOD 1, 2 y 3. Secciones {lods[0]['sections']}, {lods[1]['sections']}, {lods[2]['sections']}.
* Volúmenes cerrados y convexos, masa en Geometry, ViewGeometry y FireGeometry. Roadway de 136 triángulos. Propiedades compiladas class=house, map=house y autocenter=0.
* Binarize generó ODOL 56. Se extrajeron y se leyeron el config.bin y el P3D desde el PBO. Se verificaron caras frente al MLOD fuente, UV, dependencias de materiales y los cuerpos de colisión.
* Los rayos a cuatro alturas cruzaron ambas luces en Geometry, ViewGeometry y FireGeometry. El control desplazado fuera del hueco alcanzó ambas jambas. Se comprobaron tres tramos consecutivos a tres alturas y una banda de 1 m de anchura con 4.708 muestras de piso entre la plaza y el patio, incluido el encuentro trasero a Z=3,950 m.
* ShadowVolume de resolución 10000 en la fuente. Binarize omitió este nivel en el ODOL. La proyección de sombras y el movimiento del jugador quedan pendientes de prueba in-game con el mapa integrado. Las fotos son previas offline.

## Reconstrucción

Se usaron Blender 5.1.1 en CPU, py3d del Knowledge Pack, el lector ODOL del proyecto y las utilidades oficiales ImageToPAA, Binarize, CfgConvert y FileBank. Todos los scripts son fuentes editables. En una copia de trabajo, crear Cache, qa, Capturas, Arte, Modelo y Fuente/blt_once_to01/data. Ejecutar Scripts/materials.py con el Python del proyecto. Scripts/blender.ps1 -Template acepta una copia limpia de la plantilla TO01 original, proporcionada con el encargo. Scripts/export.py reconstruye MLOD, ODOL y PBO, y Scripts/check.py repite las mediciones del PBO.

PBO SHA256 {v['PBO_SHA256']}.
"""
    (R/'Ficha.md').write_text(info,encoding='utf8')
    fs=[R/'Ficha.md',R/'qa/verificacion.json',R/'Modelo/TO01.blend',R/'Referencias/TO01.png']
    assert 'REOPEN_OK' in (R/'qa/reopen.log').read_text(encoding='utf-8-sig',errors='replace')
    for d in [R/'Arte',R/'Capturas',R/'Scripts',R/'Fuente'/NAME,R/('@'+NAME)]:
        fs+=sorted(x for x in d.rglob('*') if x.is_file() and '__pycache__' not in x.parts)
    for pic in (R/'Capturas').glob('*.jpg'):
        with Image.open(pic) as im:assert im.size==(1440,810);im.verify()
    dest.parent.mkdir(parents=True,exist_ok=True)
    temp=dest.with_suffix('.partial')
    with zipfile.ZipFile(temp,'w',zipfile.ZIP_DEFLATED,compresslevel=5) as z:
        for f in fs:z.write(f,f.relative_to(R).as_posix())
    with zipfile.ZipFile(temp) as z:
        assert not z.testzip() and len(set(z.namelist()))==len(fs)
        for f in fs:assert z.read(f.relative_to(R).as_posix())==f.read_bytes()
    temp.replace(dest)
    print(dest,len(fs),dest.stat().st_size,sha(dest.read_bytes()))
if __name__=='__main__':deliver(Path(sys.argv[1]))




