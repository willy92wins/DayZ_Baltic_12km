from pathlib import Path
import bpy as b
from acero import PITCH,GRAIN
def aplicar(m,k,root):
 deck=k=='tablero'
 tree=m.node_tree;tree.nodes.clear();new=tree.nodes.new;link=tree.links.new
 out=new('ShaderNodeOutputMaterial');sh=new('ShaderNodeBsdfPrincipled');link(sh.outputs[0],out.inputs['Surface'])
 texdir=root/'tmp/cache'
 def image(name,file,uv=None,data=False,own=False):
  source=(root/'Arte' if own else texdir)/file
  img=b.data.images.load(str(source))
  img.name=name;img.colorspace_settings.name='Non-Color' if data else 'sRGB'
  if own:img.pack()
  img.filepath='//../'+('Arte/' if own else 'tmp/cache/')+file
  node=new('ShaderNodeTexImage');node.image=img
  if uv:link(uv,node.inputs['Vector'])
  return node
 coords=new('ShaderNodeTexCoord').outputs['UV']
 def scaled(a,b):
  v=new('ShaderNodeVectorMath');v.operation='MULTIPLY';v.inputs[1].default_value=(a,b,1);link(coords,v.inputs[0]);return v.outputs[0]
 uv=scaled(10/PITCH,3.2/PITCH) if deck else coords
 grainuv=scaled(10/GRAIN,3.2/GRAIN) if deck else scaled(2,2)
 col=image('GR01 tablero' if deck else 'GR01 · esmalte del canto','tablero_co.png' if deck else 'estria.png',coords,own=deck)
 dt=image('GR01 · microdetalle vanilla','detalle_vanilla.png',grainuv,True)
 mix=new('ShaderNodeMixRGB');mix.blend_type='OVERLAY';mix.inputs[0].default_value=.48;link(col.outputs['Color'],mix.inputs[1]);link(dt.outputs['Color'],mix.inputs[2])
 color=mix.outputs['Color']
 if not deck:
  tint=new('ShaderNodeMixRGB');tint.blend_type='MULTIPLY';tint.inputs[0].default_value=1;tint.inputs[2].default_value=(.46,.40,.34,1);link(color,tint.inputs[1]);color=tint.outputs['Color']
 link(color,sh.inputs['Base Color'])
 nm=image('GR01 · chapa estampada vanilla','relieve_vanilla.png',uv,True)
 normal=new('ShaderNodeNormalMap');normal.inputs['Strength'].default_value=.80;link(nm.outputs['Color'],normal.inputs['Color']);link(normal.outputs[0],sh.inputs['Normal'])
 sm=image('GR01 · especular de estampado','brillo_vanilla.png',uv,True)
 sep=new('ShaderNodeSeparateColor');link(sm.outputs[0],sep.inputs[0])
 rough=new('ShaderNodeMapRange');rough.inputs['To Min'].default_value=.84;rough.inputs['To Max'].default_value=.51;link(sep.outputs['Green'],rough.inputs['Value']);link(rough.outputs[0],sh.inputs['Roughness'])
 sh.inputs['Metallic'].default_value=.19 if deck else .13;sh.inputs['Specular IOR Level'].default_value=.19

