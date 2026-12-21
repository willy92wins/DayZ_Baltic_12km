"""Photographic field surface and grass only. Not exported. Uses a locally decoded terrain tile."""
from pathlib import Path
import bpy,math,random
from mathutils import Vector
def set_field(stage,mesh,mat,bs):
    root=Path(__file__).resolve().parents[1];nd=mat.node_tree.nodes;lk=mat.node_tree.links.new
    tc=nd.new('ShaderNodeTexCoord');vec=nd.new('ShaderNodeVectorMath');vec.operation='SCALE';vec.inputs[3].default_value=.55;lk(tc.outputs['Object'],vec.inputs[0])
    tile=nd.new('ShaderNodeTexImage');tile.image=bpy.data.images.load(str(root/'Cache/field.tga'));tile.image.filepath='//../Cache/field.tga';tile.image.alpha_mode='NONE';lk(vec.outputs[0],tile.inputs[0]);lk(tile.outputs[0],bs.inputs['Base Color'])
    bs.inputs['Roughness'].default_value=.96;bs.inputs['Specular IOR Level'].default_value=.09
    bump=nd.new('ShaderNodeBump');bump.inputs['Distance'].default_value=.019;bump.inputs['Strength'].default_value=.33;lk(tile.outputs[0],bump.inputs['Height']);lk(bump.outputs[0],bs.inputs['Normal']);mesh.materials.append(mat)
    length=nd.new('ShaderNodeVectorMath');length.operation='LENGTH';lk(tc.outputs['Object'],length.inputs[0])
    fade=nd.new('ShaderNodeMapRange');fade.inputs['From Min'].default_value=7.0;fade.inputs['From Max'].default_value=14.0;lk(length.outputs['Value'],fade.inputs['Value'])
    mix=nd.new('ShaderNodeMixShader');clear=nd.new('ShaderNodeBsdfTransparent')
    lk(fade.outputs[0],mix.inputs[0]);lk(bs.outputs[0],mix.inputs[1]);lk(clear.outputs[0],mix.inputs[2]);lk(mix.outputs[0],nd.get('Material Output').inputs[0])
    gen=random.Random(23);vs=[];faces=[];idx=[]
    for j in range(15000):
        x=gen.uniform(-18,18);y=gen.uniform(-15,18)
        if x*x+y*y>95:continue
        if abs(x-.17*math.sin(y*1.6))<.64+gen.uniform(-.24,.24) and abs(y)<5:continue
        if abs(x)<3.5 and abs(y)<.55 and gen.random()<.8:continue
        # Tufts of irregular lengths with a bent midrib.
        for k in range(gen.randint(4,8)):
            px=x+gen.gauss(0,.065);py=y+gen.gauss(0,.065);h=gen.uniform(.046,.20);ang=gen.uniform(0,math.tau);dx=math.cos(ang);dy=math.sin(ang);w=gen.uniform(.003,.010)
            z=-.03+.0038*px-.0032*py;i=len(vs)
            vs.extend([(px-w*dy,py+w*dx,z),(px+w*dy,py-w*dx,z),(px+dx*h*.22+w*dy*.6,py+dy*h*.22-w*dx*.6,z+h*.66),(px+dx*h*.22-w*dy*.6,py+dy*h*.22+w*dx*.6,z+h*.66),(px+dx*h*.59,py+dy*h*.59,z+h)])
            faces.extend([(i,i+1,i+2,i+3),(i+3,i+2,i+4)]);n=gen.randrange(5);idx.extend([n,n])
    me=bpy.data.meshes.new('Hierbas de estudio');me.from_pydata(vs,[],faces);ob=bpy.data.objects.new('Hierbas · solo estudio',me);stage.objects.link(ob)
    for c in [(.065,.078,.024),(.094,.10,.043),(.12,.106,.056),(.068,.095,.037),(.18,.16,.085)]:
        m=bpy.data.materials.new('Hierba de lindero');m.use_nodes=True;g=m.node_tree.nodes.get('Principled BSDF');g.inputs['Base Color'].default_value=(*c,1);g.inputs['Roughness'].default_value=.96;g.inputs['Specular IOR Level'].default_value=.1;me.materials.append(m)
    me.polygons.foreach_set('material_index',idx)