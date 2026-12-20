from ribera import *
import zipfile,shutil,copy
def lodblocks(b,o):
 e=[x.declared_end for x in o.lods]
 fmt='<%dI'%len(e)
 k=b.index(struct.pack(fmt,*e))
 s=struct.unpack_from(fmt,b,k-len(e)*4)
 assert all(j>k and j<m<=len(b)for j,m in zip(s,e))
 return [b[j:m]for j,m in zip(s,e)]
def check(i,d):
 p=data(model(i));x=obj(i);y=od.ODOL.from_bytes(d,strict=True)
 assert not y.lod_errors and x.resolutions==y.resolutions and len(x.lods)==4
 for k in ('bounding_center',):
  assert np.array_equal(xyz(getattr(x.model_info,k)),xyz(getattr(y.model_info,k)))
 a=lodblocks(p,x);b=lodblocks(d,y)
 assert a[2]==b[2]
 def solid(l):
  return (l.named_properties, [tuple(xyz(q))for seq in (l.vertices,l.normals)for q in seq],[q.vertex_indices for q in l.faces],[(s.name,s.selected_faces,s.selected_vertices,s.vertex_weights,s.sections)for s in l.named_selections])
 assert solid(x.lods[1])==solid(y.lods[1]),i
 # Binarize puede invertir la secuencia de secciones. Comprobar cara por cara dentro de cada material.
 def contact(l):
  assert 1<=len(l.sections)<=2 and len(l.normals)==len(l.vertices)
  out={}
  for s in l.sections:
   key=l.textures[s.texture_index]
   ids=[l.faces[j].vertex_indices for j in s.get_face_indices(l.faces)]
   assert key not in out
   out[key]=code(np.hstack([np.array([xyz(q)for q in vs]) for vs in (l.vertices,l.normals)])[ids].tobytes())
  return out
 assert contact(x.lods[-1])==contact(y.lods[-1]),i
 g,h=[materialize(m,pose(i),model(i))for m in (x,y)]
 assert all(np.array_equal(g[n],h[n])for n in ('grava','agua'))
 if model(i).startswith('baltic_stream_pilot/') or i==16832289:
  assert np.array_equal(g['vista'],h['vista']) and np.array_equal(g['gravaV'],h['gravaV']),i
  assert 'cp_stream_gravel_co.paa' in ' '.join(y.lods[0].textures).lower() and b'streambed_leaf_long_straight.rvmat' not in b[0].lower()
  return dict(modelo=model(i),antes=code(p),despues=code(d),huella_agua_identica=True,delta_agua_m=0,delta_grava_m=0,agua=len(h['vista']),contacto=len(h['agua']),caras=len(y.lods[0].faces),bloques_fisicos_sha256=[code(c)for c in b[1:]],solido_binario=a[1]==b[1],roadway_binario=a[3]==b[3],roadway_por_material=contact(y.lods[-1]))
 assert np.array_equal(g['vista'][:,:,::2],h['vista'][:,:,::2])
 delta=float(abs(g['vista'][:,:,1]-h['vista'][:,:,1]).max())
 if i==zt:
  # Verificar la caída por perfiles y contra el contacto original. La zona de
  # encuentro con el agua nativa incluye dos láminas a diferente altura.
  v=np.unique(h['vista'].reshape(-1,3),axis=0);x,level,z=v.T
  choose=(level>2.65)&(level<3.25)&(z-diag(x)>.0009)
  slopes=[np.diff(v[choose&(x==c),1][np.argsort(v[choose&(x==c),2])])for c in np.unique(x[choose])if sum((x==c)&choose)>2]
  assert np.max(np.hstack(slopes))<=.001
  sel=(g['vista'][:,:,1].flatten()>2.6501);pts=g['vista'].reshape(-1,3)[sel]
  contact0=lamina(h['agua'],pts[:,::2]);sel2=contact0>0
  diffs=[t['vista'][:,:,1].ravel()[sel][sel2]-contact0[sel2]for t in (g,h)]
  assert diffs[1].min()>-.001 and diffs[1].max()<=diffs[0].max()+1e-6
  assert delta<.082
 else:assert delta==0,(i,delta)
 assert len(h['gravaV'])>=9*len(g['gravaV'])
 if not len(g['gravaV']):
  u=h['gravaV'].reshape(-1,3)
  assert len(u)>0
  dz=u[:,1]-floor(u[:,::2])
  assert dz.max()<.105,(i,dz.max())
  return dict(modelo=model(i),antes=code(p),despues=code(d),huella_agua_identica=True,delta_agua_m=delta,delta_grava_m=float(max(0.,max(dz))),agua=len(h['vista']),contacto=len(h['agua']),caras=len(y.lods[0].faces),bloques_fisicos_sha256=[code(c)for c in b[1:]],solido_binario=a[1]==b[1],roadway_binario=a[3]==b[3],roadway_por_material=contact(y.lods[-1]))
 # Comprueba la superficie recompilada contra el plano físico de cada triángulo original.
 t=h['gravaV'][:len(g['gravaV'])*9];r=t.reshape(len(g['gravaV']),-1,3)
 coef=eq(g['gravaV'])
 z=r[:,:,1]-np.sum(r[:,:,::2]*coef[:,None,:2],axis=2)-coef[:,None,2]
 if np.max(abs(z))>=.0371:
  u=t.reshape(-1,3);base=lamina(g['grava'],u[:,::2])
  z=u[:,1]-base
  z=z[base>-79]
 assert np.max(abs(z))<.0371,(i,np.max(abs(z)))
 return dict(modelo=model(i),antes=code(p),despues=code(d),huella_agua_identica=True,delta_agua_m=delta,delta_grava_m=float(abs(z).max()),agua=len(h['vista']),contacto=len(h['agua']),caras=len(y.lods[0].faces),bloques_fisicos_sha256=[code(c)for c in b[1:]],solido_binario=a[1]==b[1],roadway_binario=a[3]==b[3],roadway_por_material=contact(y.lods[-1]))
def tabla(b,j=0):
 assert b[-21:]==b'\0'+hashlib.sha1(b[:-21]).digest()
 h,t,p=pbo_table(io.BytesIO(b),len(b))
 assert len(t)==[5313,2000][j] and p['prefix'].replace(chr(92),'/').strip('/')==src[j].stem
 return h,t,p
def water(root,idx=0,overrides=None):
 data0=src[idx].read_bytes();assert code(data0)==m0['archivos'][src[idx].name]
 hdr,t,p=tabla(data0,idx);h0=len(hdr)
 files={f.name:f.read_bytes()for f in (root/'native/output').glob('*.p3d')}
 assert set(files)=={r['modelo']for r in read(root/'datos.json').values()}
 v=bytearray();k=h0
 for n,f in t.items():
  assert k==f.offset
  k+=f.size
  if n in files:
   if f.original:struct.pack_into('<I',hdr,f.fields+4,len(files[n]))
   struct.pack_into('<I',hdr,f.fields+16,len(files[n]));v+=files[n]
  else:v+=data0[f.offset:k]
 assert k==len(data0)-21
 body=bytes(hdr)+v;new=body+b'\0'+hashlib.sha1(body).digest()
 hh,u,q=tabla(new,idx);assert list(t)==list(u) and p==q and len(hh)==h0
 left=hashlib.sha256();a={};b={}
 for n,r in t.items():
  j=u[n];x=data0[r.offset:r.offset+r.size];y=new[j.offset:j.offset+j.size]
  if n in files:
   assert y==files[n] and x!=y
   a[n]=code(x);b[n]=code(y)
  else:assert x==y;left.update(y)
 checks={}
 for key,row in read(root/'datos.json').items():
  i=int(key);n=row['modelo'];assert n==Path(model(i)).name
  try:checks[i]=(overrides or {}).get(i,check)(i,files[n])
  except Exception:print('ERROR',i,n,flush=True);raise
  if len(checks)%100==0:print(len(checks),flush=True)
 assert len(checks)==len(files)
 save(root/'inspeccion.json',checks)
 print('ODOL',len(checks),'fisica identica',sum(a['contacto'] for a in checks.values()),'agua',max(a['delta_agua_m']for a in checks.values()))
 return new,dict(namespace=p['prefix'],padre=code(data0),ahora=code(new),antes=a,modelos=b,conservados=len(t)-len(a),resto=left.hexdigest(),cabecera=code(hh))
def canal(root):
 payload,receipt=water(root,1)
 with (root/src[1].name).open('xb') as f:f.write(payload)
 save(root/'comparacion.json',receipt)
def pack(root,canalroot=None):
 new,receipt=water(root)
 base='@BalticPondShore/Addons/'
 original=O/'Baltic-Cauce.zip'
 name='Baltic-Ribera'
 dst=root/(name+'.zip')
 assert sha(original)==m0['mapa']=='bd4d9303f08299184caa3f179bf094c3d6b19030ac222506037060825bdb1dac'
 watername=src[0].name
 pins=m0['archivos'].copy();pins[watername]=code(new)
 with zipfile.ZipFile(original)as z,zipfile.ZipFile(dst,'x',zipfile.ZIP_DEFLATED,compresslevel=5)as w:
  assert z.namelist()==[base+n for n in pins]
  for n in z.namelist():
   if n==base+watername:
    w.writestr(zipfile.ZipInfo(n,(2026,12,15,12,0,0)),new,compress_type=zipfile.ZIP_DEFLATED,compresslevel=5)
   else:
    # Copia literal de los dos bloques ya comprimidos, valida CRC y SHA al releer.
    f=copy.copy(z.getinfo(n));at=f.header_offset;stop=f._end_offset
    assert stop>at and not (f.flag_bits&9)
    f.header_offset=w.fp.tell();z.fp.seek(at)
    left=stop-at
    while left:
     q=z.fp.read(min(4*1024**2,left));assert q;w.fp.write(q);left-=len(q)
    w.start_dir=w.fp.tell();w.filelist.append(f);w.NameToInfo[n]=f
 with zipfile.ZipFile(dst)as z:
  assert z.namelist()==[base+n for n in pins]
  for n,pin in pins.items():
   with z.open(base+n)as f:assert hashlib.file_digest(f,'sha256').hexdigest()==pin
 print('ZIP',sha(dst))
 meta=dict(unidad=m0['unidad'],fecha='2026-12-15',estado='Pulido de orillas. Relectura del paquete completo y comparación binaria de las capas físicas.',fichero=dst.name,padre=m0['mapa'],mapa=sha(dst),bytes=dst.stat().st_size,archivos=pins,zip_releido=True,probado_en_cliente=False,probado_en_servidor=False)
 for k in ('mundo','malla','malla_generada_con_mundo','malla_corresponde_a_este_mundo','navegacion','pbo'):meta[k]=copy.deepcopy(m0[k])
 meta['pbo'][watername]=receipt;meta['modelos_leidos']=read(root/'inspeccion.json')
 meta['pruebas_heredadas_de_cauce']=m0['pruebas']
 assert meta['malla_corresponde_a_este_mundo']
 save(root/(name+'.json'),meta)
if __name__=='__main__':pack(P/sys.argv[1])

