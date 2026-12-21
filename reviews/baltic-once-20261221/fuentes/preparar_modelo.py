"""Crea una copia editable de un modelo de Baltic en Windows. Requiere Python 3.10+.
Busca el ZIP individual o Baltic-Modelos.zip al lado del programa. Los recursos de
consulta proceden del catálogo DZ instalado y se quedan en la carpeta local.
No se necesita iniciar Blender para crear la copia.
"""
from pathlib import Path
from zipfile import ZipFile
from io import BytesIO
from hashlib import sha256
import argparse
import os
import subprocess

# Claves del autor y referencias externas de cada .blend. El nombre a la derecha
# es relativo a DZ. Las imágenes de autor ya empaquetadas en Blender no se repiten.
FICHAS = {
    'TO01': {
        'zip': '720a158ccf8aa2624795f5e8aa22422ee63799e6a17b95067a9d519f4ba0d80f',
        'blend': '530eb8c93a1ffa4acf98395f19d5e0c5fe5a62003bd5c2e85b3df5f30ea77ab0',
        'arte': ["Arte/base_co.png","Arte/block_co.png","Arte/leather_co.png","Arte/porcelain_co.png","Arte/red_co.png","Arte/sash_co.png","Arte/sign_co.png"],
        'previas': {
            'autor/Cache/stucco.tga': 'structures/data/plaster/housebt_plaster1_co.paa',
            'autor/Cache/lime.tga': 'structures/data/plaster/plasterwhite_old_co.paa',
            'autor/Cache/floor.tga': 'structures/data/wood/wood_planks_brown_old_co.paa',
            'autor/Cache/metal.tga': 'structures/data/metal/metal_plate_bare_co.paa',
            'autor/Cache/cement.tga': 'structures/data/concrete/concrete_bare_rough_co.paa',
            'autor/Cache/wood.tga': 'structures/data/wood/wood_planks_green_co.paa',
            'autor/Cache/brick.tga': 'structures/data/bricks/brick_wall_dirty_co.paa',
            'autor/Cache/roof.tga': 'structures/data/roof/roof_bitumen_co.paa',
            'autor/Cache/ceramic.tga': 'structures/data/floor/tiles/tiles_checker_tilted_dusty_co.paa',
            'autor/Cache/glass.tga': 'structures/furniture/decoration/wallboards/wall_board_03/data/glass_ca.paa',
            'autor/Cache/parquet.tga': 'structures/data/floor/wood_floor/floor_wood_tb_co.paa',
            'autor/Cache/tiles.tga': 'structures/data/floor/tiles/tilesbluebadroom_01_co.paa',
            'autor/Cache/enamel.tga': 'structures/data/metal/metal_white_lightrust_co.paa',
            'autor/Cache/hardwood.tga': 'structures/data/wood/wood_brown_co.paa',
        },
    },
    'KR01': {
        'zip': 'a3510e6afff1405380d4cd4104a871f9442603878b21185786184f6c6d54d992',
        'blend': '76ca7ba811aafd8ea31be493c94cd5e4ccf007ec2b5371f04bee700926c90c23',
        'arte': [],
        'previas': {
            'cache/cal.png': 'structures/data/wood/health_cc_ext_2_co.paa',
            'cache/madera.png': 'structures/data/wood/planksold_01_co.paa',
            'cache/rojo.png': 'structures/data/wood/wood_planks_reddesat_co.paa',
            'cache/zinc.png': 'structures/data/metal/metal_plates3_co.paa',
            'cache/piedra.png': 'structures/data/bricks/bricks_bridge_stone_co.paa',
            'cache/hierro.png': 'structures/data/metal/metal_grey_rusty_co.paa',
            'cache/cierre.png': 'structures/data/metal/metal_rollup_co.paa',
            'cache/duro.png': 'structures/data/wood/wood_brown_co.paa',
            'cache/pintura.png': 'structures/data/metal/metal03_co.paa',
        },
    },
    'PE01': {
        'zip': '6d129c9176e3d46f57432560d912269e0809a8c1515988da67c18114df0e2a18',
        'blend': 'b5c72d211ab47f59cdf9b9f9753e401877a449d54ce93e88919d8b59ea688bf2',
        'arte': [],
        'previas': {
            'cache/tisy_barracks_yellowoldbrickprocedural.png': 'structures/military/tisy/data/tisy_barracks_yellowoldbrickprocedural_co.paa',
            'cache/metal_green_paint.png': 'structures/data/metal/metal_green_paint_co.paa',
            'cache/glass.png': 'structures/data/windows/glass_ca.paa',
            'cache/metal_plates_old.png': 'structures/data/metal_plates_old_co.paa',
            'cache/concrete_tile_floor.png': 'structures/data/floor/tiles/concrete_tile_floor_co.paa',
            'cache/wood_plank_old.png': 'structures/data/wood/wood_plank_old_co.paa',
            'cache/wood_planks_green.png': 'structures/data/wood/wood_planks_green_co.paa',
            'cache/bricks_damage_dirt.png': 'structures/data/bricks/bricks_damage_dirt_co.paa',
        },
    },
    'SL01': {
        'zip': 'f911a1aa35be2d67cafbb70e0a4ef2e2b2917dc6a44876e8d0faf98a6194b5ec',
        'blend': '00271fb93ef4b81b28d2c7d3c758b8dd8d7ba4d3aff9e7310bc05f5fe65466fa',
        'arte': ["Arte/base_co.png","Arte/higiene_co.png","Arte/numero_co.png","Arte/porcelain_co.png","Arte/red_co.png","Arte/sash_co.png","Arte/sign_co.png","Arte/tiles_co.png"],
        'previas': {
            'autor/Cache/lime.tga': 'structures/data/plaster/plasterwhite_old_co.paa',
            'autor/Cache/floor.tga': 'structures/data/wood/wood_planks_brown_old_co.paa',
            'autor/Cache/metal.tga': 'structures/data/metal/metal_plate_bare_co.paa',
            'autor/Cache/cement.tga': 'structures/data/concrete/concrete_bare_rough_co.paa',
            'autor/Cache/wood.tga': 'structures/data/wood/wood_planks_green_co.paa',
            'autor/Cache/brick.tga': 'structures/data/bricks/housev_2i_brick_co.paa',
            'autor/Cache/roof.tga': 'structures/data/roof/roof_ethernit_co.paa',
            'autor/Cache/ceramic.tga': 'structures/data/floor/tiles/tiles_checker_tilted_dusty_co.paa',
            'autor/Cache/glass.tga': 'structures/furniture/decoration/wallboards/wall_board_03/data/glass_ca.paa',
        },
    },
    'SI01': {
        'zip': '0778dccd800ffb5f9350855a3b3f7bbfe8515e1bf25e6bd3a0b3a3b95aa63223',
        'blend': '3f339fd8047ff153aa9a1d8add7324ec77fb9f7ff597a5d0159b8be1bcc7d990',
        'arte': [],
        'previas': {
            'cache/roof_bitumen.png': 'structures/data/roof/roof_bitumen_co.paa',
            'cache/plasterwhite_old2.png': 'structures/data/plaster/plasterwhite_old2_co.paa',
            'cache/metal_green_paint.png': 'structures/data/metal/metal_green_paint_co.paa',
            'cache/glass.png': 'structures/data/windows/glass_ca.paa',
            'cache/metal_plates_old.png': 'structures/data/metal_plates_old_co.paa',
            'cache/wood_plank_old.png': 'structures/data/wood/wood_plank_old_co.paa',
            'cache/floor_white_generalstore.png': 'structures/data/floor/floor_white_generalstore_co.paa',
            'cache/wood_brown.png': 'structures/data/wood/wood_brown_co.paa',
            'cache/metal_plate_bare.png': 'structures/data/metal/metal_plate_bare_co.paa',
        },
    },
    'PU01': {
        'zip': '4fb0d0361ee5dee91f59b77c4b879a4617c93ce3a5cb0893ae4e672b3d1e092f',
        'blend': 'c00da2bf5eeee33f25e04f5a0491c02f15fba503d0c8e4f8ddb9e5829d0d5f61',
        'arte': ["Arte/board_co.png","Arte/book_co.png","Arte/chalk_co.png","Arte/paper_co.png","Arte/sash_co.png","Arte/sign_co.png"],
        'previas': {
            'autor/Cache/lime.tga': 'structures/data/plaster/plasterwhite_old_co.paa',
            'autor/Cache/floor.tga': 'structures/data/wood/wood_planks_brown_old_co.paa',
            'autor/Cache/metal.tga': 'structures/data/metal/metal_plate_bare_co.paa',
            'autor/Cache/cement.tga': 'structures/data/concrete/concrete_bare_rough_co.paa',
            'autor/Cache/wood.tga': 'structures/data/wood/wood_planks_green_co.paa',
            'autor/Cache/brick.tga': 'structures/data/bricks/housev_2i_brick_co.paa',
            'autor/Cache/roof.tga': 'structures/data/roof/roof_bitumen_co.paa',
            'autor/Cache/wetbase.tga': 'structures/data/bricks/bricks_rocks_castle_01_co.paa',
            'autor/Cache/limewash.tga': 'structures/data/plaster/housebt_plaster1_co.paa',
            'autor/Cache/base.tga': 'structures/data/bricks/bricks_rocks_castle_01_co.paa',
            'autor/Cache/linoleum.tga': 'structures/data/floor/school_floor_lino_co.paa',
            'autor/Cache/stone.tga': 'structures/data/floor/tiles/concrete_tile_floor_co.paa',
            'autor/Cache/glass.tga': 'structures/furniture/decoration/wallboards/wall_board_03/data/glass_ca.paa',
        },
    },
    'NI01': {
        'zip': '2f1e63a52d6867fb931342abc7315140383922e84ec460ccc4d7fc0abe2a985c',
        'blend': '3e7def272f1519bc96bf32f5d25e3d065b36a501e9ef886f86fa82d73f16d455',
        'arte': ["Arte/clay_co.png","Arte/firebrick_co.png","Arte/plumel_ca.png","Arte/plumer_ca.png","Arte/sign_co.png","Arte/soot_co.png"],
        'previas': {
            'autor/Cache/brick.tga': 'structures/data/bricks/housev_2i_brick_co.paa',
            'autor/Cache/worn.tga': 'structures/data/bricks/brick_wall_dirty_co.paa',
            'autor/Cache/wood.tga': 'structures/data/wood/wood_planks_browndesat_co.paa',
            'autor/Cache/pine.tga': 'structures/data/wood/wood_plank_old_co.paa',
            'autor/Cache/roof.tga': 'structures/data/metal/metal_wave_co.paa',
            'autor/Cache/rust.tga': 'structures/data/metal/metal_servicehangar_rust_co.paa',
            'autor/Cache/iron.tga': 'structures/data/metal/metal_grey_rusty_co.paa',
            'autor/Cache/cement.tga': 'structures/data/concrete/concrete_bare_rough_co.paa',
        },
    },
    'VO01': {
        'zip': '925aeadf1001ca17ec79c29278f50243115a9bf1f8273e6d27b5010119c92fb8',
        'blend': '4d2a67a22dbf69179b96a4ee9c55c40a7c73a22048c0a92ba38446fcb6f18ec6',
        'arte': [],
        'previas': {
            'cache/cal.png': 'structures/data/plaster/plaster_4x4_white_old_co.paa',
            'cache/azul.png': 'structures/data/plaster/plaster_blue_co.paa',
            'cache/gres.png': 'structures/data/floor/tiles/tiles_checker_grey_co.paa',
            'cache/ladrillo.png': 'structures/data/brick_red_old_01_co.paa',
            'cache/zinc.png': 'structures/data/metal/metal_plates3_co.paa',
            'cache/madera.png': 'structures/data/wood/planksold_01_co.paa',
            'cache/hierro.png': 'structures/data/metal/metal_grey_rusty_co.paa',
            'cache/duro.png': 'structures/data/wood/wood_brown_co.paa',
            'cache/pintura.png': 'structures/data/metal/metal08_co.paa',
            'cache/acero.png': 'structures/data/metal/metal05_co.paa',
        },
    },
    'SO01': {
        'zip': '522e5a451e9a62e67b5c2badf68e1614633842dcad2a951fbd2f61028e5d1079',
        'blend': '7060caa0220c3d5974a9718cbc3897923b55be66f29281c571c8cc6384582eaf',
        'arte': ["Arte/cast_co.png","Arte/linen_co.png","Arte/sign_co.png","Arte/split_co.png"],
        'previas': {
            'autor/Cache/gray.tga': 'structures/data/wood/woodboard_03_co.paa',
            'autor/Cache/clad.tga': 'structures/data/wood/wood_brown_co.paa',
            'autor/Cache/masonry.tga': 'structures/data/bricks/village_store_stones_co.paa',
            'autor/Cache/old.tga': 'structures/data/wood/wood_plank_old_co.paa',
            'autor/Cache/beam.tga': 'structures/data/wood/wood_brown_co.paa',
            'autor/Cache/dry.tga': 'structures/data/wood/wood_planks_browndesat_co.paa',
            'autor/Cache/floor.tga': 'structures/data/wood/planksold_01_co.paa',
            'autor/Cache/wood.tga': 'structures/data/wood/wood_planks_green_co.paa',
            'autor/Cache/pale.tga': 'structures/data/wood/wood_barkstripped_co.paa',
            'autor/Cache/metal.tga': 'structures/data/metal/metal_plate_bare_co.paa',
            'autor/Cache/roof.tga': 'structures/data/metal/metal_rust_green_co.paa',
            'autor/Cache/brick.tga': 'structures/data/brick_red_old_01_co.paa',
            'autor/Cache/stone.tga': 'structures/data/ground_rock_co.paa',
            'autor/Cache/bark.tga': 'structures/data/wood/wood_bark_old_co.paa',
            'autor/Cache/end.tga': 'structures/data/wood/wood_end_co.paa',
            'autor/Cache/iron.tga': 'structures/data/metal/metal_grey_rusty_co.paa',
            'autor/Cache/cement.tga': 'structures/data/wood/wood_plank_old_co.paa',
            'autor/Cache/glass.tga': 'structures/furniture/decoration/wallboards/wall_board_03/data/glass_ca.paa',
        },
    },
    'GR01': {
        'zip': '1d81d6b31b26ef2427a3ec039fbffe66cdb9c706aa2c45866c61f95fbe50a964',
        'blend': 'b3d95b47a943d5aa40df5a06fa4ddd3f90ea94d430b1b7d94ece13bfba5c6dce',
        'arte': [],
        'previas': {
            'autor/tmp/cache/hierro.png': 'structures/data/metal/metal_grey_rusty_co.paa',
            'autor/tmp/cache/madera.png': 'structures/data/wood/planksold_02_co.paa',
            'autor/tmp/cache/pintura.png': 'structures/data/metal/metal_green_paint_co.paa',
            'autor/tmp/cache/estria.png': 'structures/data/metal/metal_treadplate_green_co.paa',
            'autor/tmp/cache/patio.png': 'structures/data/rail_warehouse_gravel_co.paa',
            'autor/tmp/cache/detalle_vanilla.png': 'data/data/metal_detail_dt.paa',
            'autor/tmp/cache/brillo_vanilla.png': 'structures/data/metal/metal_treadplate_green_dtsmdi.paa',
            'autor/tmp/cache/relieve_vanilla.png': 'structures/data/metal/metal_treadplate_green_nohq.paa',
        },
    },
    'AL01': {
        'zip': 'c939e9e6275eae13111fb9072275fecc56a6b0ab2d4ae0dcde591e57b817b533',
        'blend': 'e184af6d4d425cf6047ecd362683ae3d5ea908c7509dffdc5993e5d4791b7b65',
        'arte': [],
        'previas': {
            'autor/Cache/wood.tga': 'structures/data/wood/wood_plank_old_co.paa',
            'autor/Cache/grey.tga': 'structures/data/wood/wood_plank_old_co.paa',
            'autor/Cache/tin.tga': 'structures/data/metal/metal_plate_bare_co.paa',
            'autor/Cache/iron.tga': 'structures/data/metal/metal_grey_rusty_co.paa',
            'autor/Cache/stone.tga': 'rocks/data/maintextures/rock_mid_co.paa',
            'autor/Cache/blue.tga': 'structures_sakhal/data/wood/wood_planks_blue_co.paa',
            'autor/Cache/ochre.tga': 'structures/data/wood/wood_planks_yellow1_co.paa',
            'autor/Cache/green.tga': 'structures/data/wood/wood_planks_green_co.paa',
            'autor/Cache/field.tga': 'structures_bliss/underground/terrain/data/en_soil_co.paa',
        },
    },
}
CONJUNTO = '611e0d2ecb328966b74f0c34dbb5b2c58c89f1d9503ce53d260b008bf6f5e16b'
AQUI = Path(__file__).resolve().parent
TOOLS = Path(os.environ.get('ProgramFiles(x86)', 'C:/Program Files (x86)')) / 'Steam/steamapps/common/DayZ Tools'


def exigir(ok, texto):
    if not ok:
        raise ValueError(texto)


def archivo(raiz, k):
    n = 'blt_once_' + k.lower() + '.zip'
    for f in (raiz / k / n, raiz / n):
        if f.is_file():
            return f.read_bytes()
    zip_todos = raiz / 'Baltic-Modelos.zip'
    exigir(zip_todos.is_file(), f'Falta {n} o {zip_todos.name} en {raiz}')
    raw = zip_todos.read_bytes()
    exigir(sha256(raw).hexdigest() == CONJUNTO, 'El ZIP de conjunto ha cambiado.')
    with ZipFile(BytesIO(raw)) as z:
        return z.read(k + '/' + n)


def destino(root, n):
    exigir(not Path(n).is_absolute() and '..' not in Path(n).parts, 'Ruta externa a la copia')
    p = root / n
    exigir(p.resolve().is_relative_to(root), 'Destino fuera de la carpeta de edición')
    p.parent.mkdir(parents=True, exist_ok=True)
    exigir(not p.exists() and not p.is_symlink(), 'Ya existe ' + str(p))
    return p


def relieve(origen, destino_png):
    """Adaptar los ejes de la normal exportada por ImageToPAA al material de Blender de GR01."""
    import struct
    import zlib
    from binascii import crc32

    def tramo(tag, datos):
        return struct.pack('>I',len(datos)) + tag + datos + struct.pack('>I',crc32(tag+datos))

    raw = origen.read_bytes()
    ancho, alto, bits, orden = struct.unpack_from('<HHBB',raw,12)
    exigir(raw[1:3] == b'\0\2' and bits == 32 and orden in (8,40) and ancho == alto == 1024,
           'Revisa la salida TGA de metal_treadplate_green_nohq.paa')
    paso = ancho * 4
    buf = bytearray(raw[18+raw[0]:18+raw[0]+alto*paso])
    exigir(len(buf) == alto*paso, 'Normal incompleta')
    # El PAA guarda X en el alfa. DayZ Tools entrega 1-X, Y, Z. El shader espera X, 1-Y, Z.
    inv = bytes(reversed(range(256)))
    r, g, b = buf[2::4].translate(inv), buf[1::4].translate(inv), buf[0::4]
    rgb = bytearray(ancho*alto*3)
    rgb[0::3], rgb[1::3], rgb[2::3] = r, g, b
    filas = range(alto) if orden == 40 else reversed(range(alto))
    datos = b''.join(b'\0'+rgb[j*ancho*3:(j+1)*ancho*3] for j in filas)
    cabe = struct.pack('>IIBBBBB',ancho,alto,8,2,0,0,0)
    with destino_png.open('xb') as f:
        f.write(b'\x89PNG\r\n\x1a\n' + tramo(b'IHDR',cabe) + tramo(b'IDAT',zlib.compress(datos)) + tramo(b'IEND',b''))


def preparar(k, raiz, dz, herramientas, salida, comprobar=False):
    meta = FICHAS[k]
    blob = archivo(raiz, k)
    exigir(sha256(blob).hexdigest() == meta['zip'], 'La versión del ZIP de autor es distinta.')
    nombre = 'Modelo/' + k + '.blend'
    with ZipFile(BytesIO(blob)) as z:
        objetos = {n: z.read(n) for n in [nombre, *meta['arte']]}
    exigir(sha256(objetos[nombre]).hexdigest() == meta['blend'], 'Editable incoherente')
    exe = herramientas / 'Bin/ImageToPAA/ImageToPAA.exe'
    if meta['previas']:
        exigir(exe.is_file(), f'Falta {exe}. Indica --tools con el directorio de DayZ Tools.')
    fuentes = {}
    for ruta, n in meta['previas'].items():
        orig = (dz / n).resolve()
        exigir(orig.is_file() and orig.suffix.lower() == '.paa' and orig.is_relative_to(dz.resolve()),
                f'Revisa --dz. Falta {n} en el catálogo local.')
        fuentes[ruta] = orig
    if comprobar:
        print(k, 'Editable verificado.', len(fuentes), 'referencias externas localizadas.')
        return
    root = salida.resolve() / (k + '-' + meta['zip'][:8])
    exigir(not root.exists(), f'Ya tienes una copia en {root}. Elige otra carpeta con --destino.')
    root.mkdir(exist_ok=False, parents=True)
    for ruta, orig in fuentes.items():
        dest = destino(root, ruta)
        normal = k == 'GR01' and dest.name == 'relieve_vanilla.png'
        convertido = destino(root, 'cache/normal_dz.tga') if normal else dest
        subprocess.run([str(exe), str(orig), str(convertido)], cwd=root, check=True, timeout=90,
                       env=dict(os.environ, TEMP=str(root), TMP=str(root)),
                       creationflags=subprocess.CREATE_NO_WINDOW, stdout=subprocess.DEVNULL)
        if normal:
            relieve(convertido, dest)
            convertido.unlink()
        exigir(dest.is_file() and dest.stat().st_size > 100, 'Revisa la textura ' + orig.name)
    for n in meta['arte']:
        with destino(root, 'autor/' + n).open('xb') as f:
            f.write(objetos[n])
    target = destino(root, 'autor/' + nombre)
    with target.open('xb') as f:
        f.write(objetos[nombre])
    print('Abre en Blender', root / 'autor' / nombre)
    return root / 'autor' / nombre


def main():
    arg = argparse.ArgumentParser(description=__doc__)
    arg.add_argument('codigo', type=str.upper, choices=FICHAS)
    arg.add_argument('--fuentes', type=Path, default=AQUI, help='Carpeta con los ZIP')
    arg.add_argument('--dz', type=Path, default=Path('P:/dz'), help='Carpeta DZ del proyecto local')
    arg.add_argument('--tools', type=Path, default=TOOLS, help='Carpeta de DayZ Tools')
    arg.add_argument('--destino', type=Path, default=AQUI / 'Editables', help='Salida de la copia local')
    arg.add_argument('--comprobar', action='store_true', help='Comprueba las dependencias sin escribir')
    a = arg.parse_args()
    try:
        preparar(a.codigo, a.fuentes, a.dz, a.tools.resolve(), a.destino, a.comprobar)
    except (ValueError, OSError, subprocess.SubprocessError) as e:
        arg.error(str(e))


if __name__ == '__main__':
    main()
