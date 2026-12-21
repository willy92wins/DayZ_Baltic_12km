"""Abre el .blend ya montado. Modo predeterminado: sustitutos procedurales originales y portátiles.
KR01_VANILLA=1: conectar los PNG decodificados localmente desde la instalación de DayZ."""
import bpy as b, os, sys
from pathlib import Path
src=Path(__file__).parent
sys.path.insert(0,str(src))
from materia import BOX,CACHE,roles,OUT
for area in ('CONFIG','SCRIPTS','DATAFILES','EXTENSIONS'):assert Path(b.utils.user_resource(area)).resolve().is_relative_to(BOX.resolve())
active=os.environ.get('KR01_VANILLA')=='1'
colors={'cal':((.17,.145,.12),(.69,.66,.58)),'madera':((.07,.054,.04),(.36,.29,.21)),'piedra':((.19,.17,.145),(.39,.36,.28)),'rojo':((.095,.035,.025),(.38,.095,.06)),'zinc':((.088,.095,.09),(.22,.235,.22)),'hierro':((.065,.047,.034),(.25,.215,.155)),'cierre':((.095,.100,.095),(.36,.37,.31))}
for k,(stem,sz)in roles.items():
 if not stem:continue
 m=b.data.materials['KR01 · '+k];tr=m.node_tree;old=next(v for v in tr.nodes if v.type=='TEX_IMAGE')
 p=tr.nodes.get('Principled BSDF');bump=next(v for v in tr.nodes if v.type=='BUMP')
 if active:
  path=CACHE/(k+'.png');assert path.is_file()
  old.image.filepath=str(path);old.image.reload();out=old.outputs['Color']
 else:
  # Source-authored colors/noise: no pixels sampled from the game are embedded.
  uv=tr.nodes.new('ShaderNodeTexCoord');mapping=tr.nodes.new('ShaderNodeVectorMath');mapping.operation='MULTIPLY'
  wood=k in ('madera','rojo','cal')
  mapping.inputs[1].default_value=(30,2,1) if wood else (5,8,1)
  tr.links.new(uv.outputs['UV'],mapping.inputs[0]);noise=tr.nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=3.0;noise.inputs['Detail'].default_value=4.
  tr.links.new(mapping.outputs[0],noise.inputs[0]);ramp=tr.nodes.new('ShaderNodeValToRGB')
  for i,c in enumerate(colors[k]):ramp.color_ramp.elements[i].color=(*c,1)
  tr.links.new(noise.outputs[0],ramp.inputs[0]);out=ramp.outputs['Color']
  if wood or k in ('cierre','zinc'):
   wave=tr.nodes.new('ShaderNodeTexWave');wave.wave_type='BANDS';wave.bands_direction='X';wave.inputs['Scale'].default_value=3 if wood else 2
   tr.links.new(uv.outputs['UV'],wave.inputs['Vector']);r=tr.nodes.new('ShaderNodeValToRGB');r.color_ramp.elements[0].color=(.28,.25,.23,1);r.color_ramp.elements[1].position=.045;r.color_ramp.elements[1].color=(1,1,1,1);tr.links.new(wave.outputs[0],r.inputs[0])
   mix=tr.nodes.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=.84;tr.links.new(out,mix.inputs[1]);tr.links.new(r.outputs[0],mix.inputs[2]);out=mix.outputs[0]
 tr.links.new(out,p.inputs['Base Color']);tr.links.new(out,bump.inputs['Height'])
doc=b.data.texts.get('KR01 · Materiales') or b.data.texts.new('KR01 · Materiales')
doc.clear();doc.write('Kronstadt · Estación de salvamento. La copia portátil utiliza sustitutos procedurales propios para siete superficies. Para conectar los mismos materiales y UV de las capturas, consulta Ficha.md. Las texturas de DayZ se leen de la instalación local.\\n')
b.context.scene['Estado de materiales']='Vanilla local' if active else 'Vista portátil procedural; PBO y capturas usan vanilla'
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(OUT/'Modelo/KR01.blend'),compress=True)

