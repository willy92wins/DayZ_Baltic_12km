from medidas import *
import zipfile
mprev=read(O/'Baltic-Pasos.json')
patch=np.load(prior/'evidencia/cambios.npz');g=grid.copy()
assert np.array_equal(g.flat[patch['nodo']],patch['ahora'])
g.flat[patch['nodo']]=patch['antes']
assert hashlib.sha256(g.tobytes()).hexdigest()==mprev['controles']['altura_sha']
ii=16817686
name='baltic_water_v30.pbo'
with zipfile.ZipFile(O/'Baltic-Pasos.zip')as zp:blob=zp.read('@BalticPondShore/Addons/'+name)
assert hashlib.sha256(blob).hexdigest()==mprev['archivos'][name]
tab=pbo_table(io.BytesIO(blob),len(blob))[1]
rec=tab[model(ii).split('/',1)[1]]
data0=blob[rec.offset:rec.offset+rec.size]
o=od.ODOL.from_bytes(data0,strict=True)
rows=materialize(o,pose(ii),model(ii))
ext={}
for k,id0 in [('SU',19400239),('Z1',ii)]:
 ext[k]=[]
 for d in dbs:
  a,i=d.local('laminas',*win[k],ids=True)
  b,j=d.local('lechos',*win[k],ids=True)
  b=b[j!=id0]
  if k=='Z1':
   a=np.concatenate([a[i!=ii],rows['vista' if d.visible else 'agua']])
   b=np.concatenate([b,rows['gravaV' if d.visible else 'grava']])
  w=wet(a,g,b,win[k])
  start,end=sides(w,k)
  dist=start.distance(end)
  old=mprev['uniones'][k]['visible' if d.visible else 'contacto']['distancia_entre_partes']
  print(k,d.visible,dist,old)
  assert dist>.1 and abs(dist-old)<.0002
  ext[k].append([start.wkb.hex(),end.wkb.hex()])
save(P/'extremos.json',ext)
