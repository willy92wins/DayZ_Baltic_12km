from comun import *
from copy import deepcopy
anterior=D/'N1';actual=D/'O1'
old='45b4194cb9c007105e0502a8340b2062856494132639675005104f4aa0a03303'
name='narva_trial.pbo';modelo='baltic_trial.wrp';malla='navmesh/baltic_trial.nm'
def control(b,met):
 p=io.BytesIO(b)
 hd,t,c=pbo_table(p,len(b))
 assert b[-21:]==b'\0'+hashlib.sha1(memoryview(b)[:-21]).digest()
 u=t[modelo]
 assert u.size==met['bytes']and code(memoryview(b)[u.offset:u.offset+u.size])==met['wrp']
 v=t[malla]
 assert code(memoryview(b)[v.offset:v.offset+v.size])==A['malla']
 return hd,t,c
suelo=D/'optima4'
def resultados(a):
 p=a['pbo'][name];q=p['namespace']+'/'
 ant={k:v for k,v in p['recursos'].items()if k.startswith('data/layers/')}
 capa=read(suelo/'texturas.json')
 data=(suelo/'piel.zip').read_bytes()
 assert code(data)==capa['archivo']
 tabla=read(suelo/'piezas.json')
 d={}
 with zipfile.ZipFile(io.BytesIO(data))as f:
  assert len(f.namelist())==len(tabla)and set(f.namelist())==set(tabla)
  for n,o in tabla.items():
   assert n.startswith(q+'data/layers/')
   k=n[len(q):]
   b=f.read(n);h=code(b)
   assert h==o['resultado']and len(b)==o['bytes']and h!=o['base']
   if ant.get(k)!=h:
    assert k.startswith('data/layers/m_')and k.endswith('_lca.paa')
    d[k]=(b,ant.get(k,o['base']))
 assert set(ant)<={n[len(q):]for n in tabla}
 print('Materiales anteriores',len(ant),'actuales',len(tabla),'cambios',len(d),'nuevos',len(tabla)-len(ant),flush=True)
 assert d
 return d,capa['estado']
def nuevo_pbo(body,k,wrp,world,repo):
 encabezado,tabla,attrs=control(body,k['terreno'])
 h=bytearray(encabezado)
 assert set(repo)<=set(tabla)
 cambios={modelo:(wrp,k['mundo']),**repo}
 largo=len(body)
 for nombre,(pieza,sha0)in cambios.items():
  e=tabla[nombre]
  if e.original:struct.pack_into('<I',h,e.fields+4,len(pieza))
  struct.pack_into('<I',h,e.fields+16,len(pieza))
  largo+=len(pieza)-e.size
 hd,t1,props=pbo_table(io.BytesIO(h),largo)
 assert hd==h and props==attrs and list(t1)==list(tabla)
 antes=memoryview(body)
 buf=bytearray(h)
 for n,e in tabla.items():
  assert len(buf)==t1[n].offset
  b=antes[e.offset:e.offset+e.size]
  if n in cambios:
   v,h0=cambios[n]
   assert code(b)==h0 and code(v)!=h0
   buf.extend(v)
  else:buf.extend(b)
 buf.extend(b'\0'+hashlib.sha1(buf).digest())
 assert len(buf)==largo
 return buf,hd
def comprobar(antes,despues,k,world,repo):
 h0,t0,p0=control(antes,k['terreno']);h1,t1,p1=control(despues,world)
 assert list(t1)==list(t0)and p0==p1 and len(h0)==len(h1)
 c=bytearray(h1)
 a=memoryview(antes);b=memoryview(despues)
 total=0
 for n,u in t0.items():
  v=t1[n];assert u.fields==v.fields
  x=a[u.offset:u.offset+u.size];y=b[v.offset:v.offset+v.size]
  if n==modelo or n in repo:
   assert code(x)!=code(y)
   if n in repo:
    assert code(x)==repo[n][1]and y==repo[n][0]
   else:assert code(y)==world['wrp']
   total+=1
   f=u.fields
   if u.original:
    assert v.original==v.size
    c[f+4:f+8]=h0[f+4:f+8]
   c[f+16:f+20]=h0[f+16:f+20]
  else:assert x==y
 assert total==1+len(repo)and h0==c
 return len(t0)
def paquete():
 src=anterior/(pack+'.zip');out=actual/src.name
 a=read(src.with_suffix('.json'))
 assert a['mapa']==old and a['padre']==A['mapa']
 mundo=read(actual/'wrp.json')
 for k in ('objetos','movidos','inventario','catalogo','simbolos','suelo','vegetacion'):assert mundo[k]==a['terreno'][k],k
 wrp=(actual/modelo).read_bytes()
 assert code(wrp)==mundo['wrp']and len(wrp)==mundo['bytes']
 repo,capas=resultados(a)
 print('Leyendo el archivo N',src.stat().st_size,flush=True)
 previo=src.read_bytes();assert code(previo)==old
 z1=io.BytesIO();dato=deepcopy(a)
 with zipfile.ZipFile(io.BytesIO(previo))as z,zipfile.ZipFile(z1,'w')as writer:
  lista=z.namelist()
  assert lista==['@BalticPondShore/Addons/'+n for n in ('baltic_water_v30.pbo','baltic_stream_pilot.pbo',name)]
  for i in lista:
   n=Path(i).name
   b=z.read(i);assert code(b)==a['archivos'][n]
   if n==name:
    b,h=nuevo_pbo(b,a,wrp,mundo,repo)
    p=dato['pbo'][n]
    p.update(ahora=code(b),cabecera=code(h),bytes=len(b))
    p['recursos'][modelo]=mundo['wrp']
    p['modificados']+=len(set(repo)-set(p['recursos']))
    p['conservados']-=len(set(repo)-set(p['recursos']))
    p['recursos'].update({t:code(v[0])for t,v in repo.items()})
    assert p['modificados']+len(p['agregados'])==len(p['recursos'])
    dato['archivos'][n]=p['ahora']
   print('PBO',n,len(b),flush=True)
   zi=zipfile.ZipInfo(i,(2026,12,17,0,0,0))
   writer.writestr(zi,b,compress_type=zipfile.ZIP_DEFLATED,compresslevel=5)
   del b
 contenido=z1.getvalue()
 put(out,contenido)
 pin=code(contenido)
 del contenido,z1
 res=out.read_bytes()
 assert code(res)==pin
 print('Verificando desde disco',pin,len(res),flush=True)
 with zipfile.ZipFile(io.BytesIO(previo))as z,zipfile.ZipFile(io.BytesIO(res))as w:
  assert w.namelist()==lista
  for i in lista:
   n=Path(i).name;t=w.read(i);ant=z.read(i)
   assert code(t)==dato['archivos'][n]
   if n==name:cuenta=comprobar(ant,t,a,mundo,repo)
   else:assert t==ant
   del t,ant
 dato.update(capas=capas,mundo=mundo['wrp'],terreno=mundo,mapa=pin,bytes=len(res),intermedio=old)
 assert dato['malla']==A['malla']and dato['malla_sin_regenerar']and not dato['malla_corresponde_a_este_mundo']
 assert not dato['probado_en_cliente']and not dato['probado_en_servidor']
 save(out.with_suffix('.json'),dato)
 save(E/'cambioNO.json',dict(antes=old,despues=pin,conservados=['baltic_water_v30.pbo','baltic_stream_pilot.pbo'],cambio=[name,modelo],wrp=[a['mundo'],mundo['wrp']],pbo_mundo=cuenta,conservados_mundo=cuenta-1-len(repo),cambio_lca=sorted(repo),bytes=len(res)))
 print('Candidato',pin,dato['archivos'],flush=True)
if __name__=='__main__':paquete()
