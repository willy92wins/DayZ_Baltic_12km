from sedan import *
def read_commit(t):
 doc=read(D/('rodaje'+t)/'geo-drive.json');ch=doc['pin'][:12];folder=D/('rodaje'+t)
 mini=read(folder/('mini-'+ch+'.json'));f=folder/('items-'+mini['files_pin'][:12]+'.zip');assert sha(f)==mini['files_pin']
 with zipfile.ZipFile(f)as z:
  init=z.read('init.c').decode();rt=z.read('routes.csv');pb=z.read('baltic_drive_input.pbo')
 assert code(rt)==mini['mission']['files']['routes.csv']
 assert code(init.encode())==mini['mission']['files']['init.c']
 return init.replace(mini['mission']['log'][:-4],'nombre'),rt,pb
def check():
 assert read_commit('K')==read_commit('M')
 a,b=(read(D/(k+'/conduccion-'+k[0]+'.json'))for k in ('K2','M'))
 assert a['modelo']==b['modelo'] and a['referencia']==b['referencia'] and a['registro']!=b['registro']
 info={}
 for c,d in zip(a['casos'],b['casos']):
  assert c['caso']==d['caso'] and c['inverso']==d['inverso'] and c['continuo'] and d['continuo']
  for i0,(u,v)in enumerate(zip(c['pasos'],d['pasos'])):
   assert u['s']==v['s'] and u['tramo']==v['tramo']
   for j in ('kmh','u'):
    assert max(abs(p-q)for p,q in zip(u[j],v[j]))<(.91 if j=='kmh' else .17)
   keys=['vertical_mm','acel_y','giro_lateral_deg_s','giro_cabeceo_deg_s']
   def numbers(u,v):return {j:[u[j],v[j],round((v[j]-u[j])/u[j]*100,1)]for j in keys}
   q=numbers(u,v);n=numbers(u['partes'][1],v['partes'][1])
   name=['Eje','Hacia el sur','Hacia el norte'][c['caso']]+(' · norte' if v['s']<250 else ' · sur')
   info[name]=dict(todo=q,centro=n,velocidad=v['kmh'],anterior=u['kmh'])
   print(name,*[(y[0],y[1]) for y in q.values()], 'centro',n['vertical_mm'][:2],n['acel_y'][:2])
 save(D/'M/contraste.json',dict(antes=a['archivo'],despues=b['archivo'],comparaciones=info))
if __name__=='__main__':check()
