"""Elementos de presentación. Ninguno se exporta al juego."""
def ambientar(b,stage,mesh,ground,gm,cache):
 from pathlib import Path
 import math, numpy as np
 tree=gm.node_tree;link=tree.links.new;bs=tree.nodes.get('Principled BSDF')
 tex=tree.nodes.new('ShaderNodeTexImage');tex.image=b.data.images.load(str(cache/'patio.png'));tex.image.name='Grava vanilla de presentación'
 co=tree.nodes.new('ShaderNodeTexCoord');scale=tree.nodes.new('ShaderNodeVectorMath');scale.operation='SCALE';scale.inputs['Scale'].default_value=.55;link(co.outputs['Object'],scale.inputs[0]);link(scale.outputs[0],tex.inputs['Vector']);link(tex.outputs[0],bs.inputs['Base Color'])
 bump=tree.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.27;bump.inputs['Distance'].default_value=.03;link(tex.outputs[0],bump.inputs['Height']);link(bump.outputs[0],bs.inputs['Normal']);bs.inputs['Roughness'].default_value=.86
 def mat(name,t,metal=0):
  m=b.data.materials.new(name);m.use_nodes=True;nt=m.node_tree;sh=nt.nodes.get('Principled BSDF');sh.inputs['Base Color'].default_value=(*t,1);sh.inputs['Metallic'].default_value=metal;sh.inputs['Roughness'].default_value=.79;return m
 rng=np.random.default_rng(591)
 # Low horizon of zinc grain bins behind the eastern yard.
 zinc=mat('Galvanizado del silo lejano',(.22,.235,.215),.36); dark=mat('Juntas del cereal',(.099,.104,.094),.41)
 def cycl(name,x,y,rings,materials):
  v=[];f=[];ids=[];n=48
  for r,z in rings:
   v.extend([(x+r*math.cos(2*math.pi*j/n),y+r*math.sin(2*math.pi*j/n),z) for j in range(n)])
  for i in range(len(rings)-1):
   for j in range(n):
    k=i*n+j;l=i*n+(j+1)%n;f.append([k,l,l+n,k+n]);ids.append(1 if i%4==0 else 0)
  ob=mesh(stage,name,v,f)
  for m in materials:ob.data.materials.append(m)
  for poly,idx in zip(ob.data.polygons,ids):poly.material_index=idx
 for x,y,h in [(47,30,4.4),(53,27.5,4.8),(59,25,4.4)]:
  rings=[(2.8,-.4),(2.8,.24)]
  for z in np.arange(.25,h,.25):rings.extend([(2.81,z),(2.86,z+.035),(2.82,z+.13),(2.81,z+.20)])
  rings.extend([(2.96,h+.31),(.28,h+2.01),(.28,h+2.24),(.02,h+2.26)])
  cycl('Silo del patio · escenografía',x,y,rings,[zinc,dark])
 # Little scraps of verge flora frame the edges; keep the approach clear.
 v=[];f=[];palette=[mat('Hierba basal '+str(i),c)for i,c in enumerate([(.078,.087,.032),(.145,.132,.066),(.11,.124,.050),(.16,.149,.092)])];indices=[]
 for i in range(14000):
  x=rng.uniform(-25,30);y=rng.uniform(-21,25)
  if abs(y)<2.52+.18*math.sin(x*.65) or rng.uniform()>.39+.34*math.sin(x*.7+y)*math.cos(y*.5):continue
  for j in range(rng.integers(3,8)):
   dx,dy=rng.uniform(-.045,.045,2);z=-.021+.00056*x-.0031*y
   a=rng.uniform(0,6.28);l=rng.uniform(.028,.14);w=rng.uniform(.003,.011);u=math.cos(a);t=math.sin(a);idx=len(v)
   v.extend([(x+dx-u*w,y+dy-t*w,z),(x+dx+u*w,y+dy+t*w,z),(x+dx-.25*t*l,y+dy+.25*u*l,z+l)])
   f.append([idx,idx+1,idx+2]);indices.append(rng.integers(4))
 ob=mesh(stage,'Hierbas de la cuneta',v,f)
 for m in palette:ob.data.materials.append(m)
 for poly,idx in zip(ob.data.polygons,indices):poly.material_index=int(idx)

