from tejer import *
def lodblocks(b,o):
 e=[x.declared_end for x in o.lods]
 fmt='<%dI'%len(e)
 k=b.index(struct.pack(fmt,*e))
 s=struct.unpack_from(fmt,b,k-len(e)*4)
 assert all(j>k and j<m<=len(b)for j,m in zip(s,e))
 return [b[j:m]for j,m in zip(s,e)]
def by_texture(l):
 return Counter((l.textures[s.texture_index] if s.texture_index>=0 else '-',tuple(f.vertex_indices))for s in l.sections for f in sel(l,s))
def road(b,l):
 # Un registro por grupo. Se pueden invertir los grupos, pero no sus caras ni sus propiedades.
 rec=[struct.pack('<B3H',3,*f.vertex_indices)for f in l.faces]
 raw=b''.join(rec)
 assert b.count(raw)==1
 start=b.index(raw)
 tail=b[start+len(raw):]
 assert len(l.sections)==2 and int.from_bytes(tail[:4],'little')==2
 parts=[]
 for j,s in enumerate(l.sections):
  assert s.short_indices and s.mat_name==''and s.material_index==-1 and len(s.area_over_tex)==2
  z=tail[4+j*43:4+(j+1)*43]
  assert struct.unpack_from('<ii',z)==(s.face_lower,s.face_upper)
  assert struct.unpack_from('<h',z,20)[0]==s.texture_index
  parts.append((z[8:],b''.join(rec[k]for k in s.get_face_indices(l.faces))))
 return b[:start],sorted(parts),tail[90:]
def storefaces(l):
 # Comprobar la orientación y posición de cada cara, por textura e independientemente del orden de secciones.
 verts=[struct.pack('<3f',*xyz(q))for q in l.vertices]
 keys=Counter()
 for s in l.sections:
  tex=l.textures[s.texture_index]if s.texture_index>=0 else ''
  for f in sel(l,s):
   v=[verts[j]for j in f.vertex_indices]
   keys[tex,min([b''.join(v[n:]+v[:n]) for n in range(len(v))])]+=1
 assert sum(keys.values())==len(l.faces)
 return keys
def corner(f):
 return [(v.point_index,v.normal_index,v.uv,tuple((i,uv)for i,uv in v.uv_sets.items()if uv!=(0.,0.)))for v in f.vertices]
def in_source(root,i):
 raw=source(i).read_bytes();post=(root/'project/tramos'/Path(model(i)).name).read_bytes()
 p,end=first(raw);q,stop=first(post)
 assert raw[end:]==post[stop:]
 assert len(p.faces)==len(q.faces) and p.facenormals==q.facenormals
 assert [a.coords for a in p.points]==[b.coords for b in q.points]
 for a,b in zip(p.faces,q.faces):
  assert (a.texture,a.flags)==(b.texture,b.flags)
  if grava(a.texture):
   assert b.material.replace('\\','/')==mat and [v[:2]for v in corner(a)]==[v[:2]for v in corner(b)]
  else:assert a.material==b.material and corner(a)==corner(b)
 return code(post)
def UVs(i,l):
 k=at[i];p,q,x,z,width=local(k)
 s,=[s for s in l.sections if l.textures[s.texture_index]==stone]
 material=l.materials[s.material_index]
 assert material.material_name.replace('\\','/')==mat
 v=np.unique([j for f in sel(l,s)for j in f.vertex_indices])
 verts=np.array([xyz(q)for q in l.vertices])[v]+pose(i)[3]
 u0,u1=[np.array(u.uv_data).reshape(-1,2)[v]for u in l.uv_sets]
 proj=verts[:,::2]/[4.8,-4.8]-np.round(np.array([x,z])/[4.8,-4.8])
 fine=np.max(abs(proj-u0))*4.8
 xy=(u1*dim-tilepos(k))/N
 position=[x,z]+(xy-.5)*[width,-width]
 delta=np.max(abs(position-verts[:,::2]))
 return float(fine),float(delta)
def compare(root,i):
 a=data(model(i)); b=(root/'native/output'/Path(model(i)).name).read_bytes()
 x=od.ODOL.from_bytes(a,strict=True);y=od.ODOL.from_bytes(b,strict=True)
 assert not x.lod_errors and not y.lod_errors and x.resolutions==y.resolutions and len(x.lods)==4
 for k in ('bounding_center',):
  assert np.array_equal(xyz(getattr(x.model_info,k)),xyz(getattr(y.model_info,k)))
 u,v=lodblocks(a,x),lodblocks(b,y)
 assert u[0]!=v[0] and mask.replace('/','\\').encode()in v[0].lower()
 before=x.lods[0];after=y.lods[0]
 assert storefaces(before)==storefaces(after),(i,'caras visibles')
 assert storefaces(x.lods[1])==storefaces(y.lods[1]),(i,'geom')
 assert u[1]==v[1]and u[2]==v[2],(i,'bloques',u[1]==v[1],u[2]==v[2])
 if u[3]!=v[3]:
  assert road(u[3],x.lods[3])==road(v[3],y.lods[3]),(i,'orden de secciones de apoyo')
 assert by_texture(x.lods[3])==by_texture(y.lods[3])
 assert storefaces(x.lods[3])==storefaces(y.lods[3])
 uv0,uv1=UVs(i,after)
 # La unidad del control es el texel de la máscara. Cada región abarca entre 32 y 74 m.
 paso=local(at[i])[4]/N
 assert uv1/paso<.10 and uv0<.009,(i,uv1/paso,uv0)
 if i==19399459:
  from copy import deepcopy
  bad=deepcopy(after);bad.uv_sets[1].min_u+=.008
  assert UVs(i,bad)[1]/paso>1.,'control negativo de atlas'
  assert storefaces(after)!=storefaces(y.lods[3])
 j=in_source(root,i)
 return dict(id=i,modelo=model(i),sector=at[i],antes=code(a),despues=code(b),mlod=j,original=sha(source(i)),agua=len(getgeo(i)[1]),grava=len(getgeo(i)[0]),caras=[len(q.faces)for q in x.lods],bloques_literales=[k==l for k,l in zip(u,v)],huella_agua_identica=True,caras_visuales_iguales=True,roadway_por_material=True,mlod_no_visual_identico=True,error_uv_m=uv0,error_mezcla_m=uv1,error_mezcla_texels=uv1/paso)
def control(root):
 info={}
 for i in siteids:
  try:
   c=compare(root,i);info[str(i)]=c
   print(i,c['bloques_literales'],round(c['error_uv_m']*1000,3),round(c['error_mezcla_m']*1000,3),flush=True)
  except Exception as e:
   import traceback
   print(i,traceback.format_exc()[-295:],flush=True)
 assert len(info)==len(siteids)
 save(root/'comparado.json',info)
if __name__=='__main__':control(D/sys.argv[1])
