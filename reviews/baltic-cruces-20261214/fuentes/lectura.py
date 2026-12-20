from acabar import *
from copy import deepcopy
import zipfile
def inspect():
 note=read(P/'zip.json');root=P/'obra02';pre=root/'previa'
 g=np.load(P/'alturas_finales.npy')
 assert hashlib.sha256(g.tobytes()).hexdigest()==read(root/'relectura.json')['altura_sha']==read(P/'resumen.json')['relieve_sha']
 datafiles={}
 files=read(P/'finales/models.json')
 with zipfile.ZipFile(pre/'Baltic-Cruces.zip') as archive:
  for i in [0,2]:
   f=src[i]
   e=archive.getinfo('@BalticPondShore/Addons/'+f.name)
   with archive.open(e) as fp:
    _,tab,_=pbo_table(fp,e.file_size)
    for row in files:
     n=row['name']
     if n.startswith(namespaces[i]+'/'):
      rec=tab[n[len(namespaces[i])+1:]]
      fp.seek(rec.offset);datafiles[n]=fp.read(rec.size)
      assert hashlib.sha256(datafiles[n]).hexdigest()==row['compiled']
 db,ad,report=dbcompiled(P/'finales',datafiles)
 assert read(P/'pasos.json')['controles']==json.loads(json.dumps(report))
 joins=deepcopy(m0['uniones']);controls={}
 for k in ['SU','Z1','LE','SA']:
  waters=[]
  for t,d in zip(['contacto','visible'],db):
   before=initial(k,d.visible) if k in ['SU','Z1'] else sh.from_wkb(bytes.fromhex(read(P/f'cauce-{k}.json')['w']))
   ends=sides(before,k)
   assert ends[0].distance(ends[1])>.1
   now=river(d,k,g);waters.append(now)
   parts=components(now)
   idx=[max(range(len(parts)),key=lambda i:parts[i].intersection(p).area)for p in ends]
   a,b=[parts[i]for i in idx]
   body=dict(unida=idx[0]==idx[1],indices=idx,solape=[round(o.intersection(j).area,3)for o,j in zip(ends,[a,b])],distancias=[round(o.distance(j),6)for o,j in zip(ends,[a,b])],distancia_entre_partes=round(a.distance(b),4))
   print(k,t,body)
   assert body['unida'] and min(body['solape'])>1
   joins[k][t]=body
  shared=waters[0].intersection(waters[1])
  controls[k]={str(r):wetcheck(k,shared,r)for r in (0,.15,.25,.3,.5,.6,.7,.85,1.,1.25)}
  print('común',k,controls[k])
  assert controls[k]['0']
  if k in ('LE','SA'):
   assert controls[k]['0.6']
  else:
   # The mesh overlay snaps to a 10 micron lattice. Distinguish the raw path from an erosion test on a sealed lattice.
   cc=shared.buffer(.000012).buffer(-.000012)
   controls[k]['tolerancia_12um']={str(r):wetcheck(k,cc,r)for r in (0,.15,.25,.3,.5,.6,.7,.85,1.,1.25)}
   print(k,'efecto redondeo',cc.symmetric_difference(shared).area,controls[k]['tolerancia_12um'])
   assert controls[k]['tolerancia_12um'][{'Z1':'1.0','SU':'0.25'}[k]]
   if k=='SU':
    assert all(t[2]>0 for t in read(P/'pasos.json')['profundidades'])
    fine=[]
    import geometria as geom
    # Re-cut directly at finer tolerances on the unmodified model triangles.
    import inspect as ins
    for decimals in (6,7,8):
     context=vars(geom).copy()
     for fn in (geom.join,geom.wet):
      exec(ins.getsource(fn).replace('grid_size=.00001','grid_size=1e-'+str(decimals)),context)
     a,b=[context['wet'](d.local('laminas',*win[k]),g,d.local('lechos',*win[k]),win[k])for d in db]
     direct=a.intersection(b)
     fine.append([decimals,*[wetcheck(k,direct,r)for r in (0,.15,.25,.30)]])
    print('precisión',fine)
    controls[k]['decimales_y_erosion_0_015_025_030']=fine
 assert len(joins)==19 and all(r[t]['unida']for r in joins.values()for t in ('contacto','visible'))
 assert all(v[0]<0 for item in read(P/'anclajes.json').values() for v in item['ahora'])
 save(P/'uniones.json',joins);save(P/'solapes.json',controls)
 print('conexiones',len(joins))
if __name__=='__main__':inspect()