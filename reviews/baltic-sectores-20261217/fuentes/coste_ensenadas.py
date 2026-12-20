from comun import *
from publicar import leer_csv,tabla
def calcular():
 ed=read(E/'edicion-N.json')
 arc=Path(ed['carpeta'])/(pack+'.zip')
 beta=D/'N1';meta=read(beta/(pack+'.json'))
 assert ed['mapa']==meta['mapa'] and ed['terreno']==meta['mundo']
 # Usar el WRP distribuido, los centros de los modelos nativos y el plano que se entrega.
 t=meta['terreno']
 with zipfile.ZipFile(arc)as z:
  nm='@BalticPondShore/Addons/narva_trial.pbo'
  with z.open(nm)as data:
   h,n,p=pbo_table(data,z.getinfo(nm).file_size)
   it=n['baltic_trial.wrp']
   assert it.size==t['bytes']
   data.seek(it.offset)
   wrp=data.read(it.size)
 assert code(wrp)==t['wrp']==ed['terreno']
 filas=np.frombuffer(wrp,'<u4',offset=t['offset'],count=t['objetos']*16).reshape(-1,16)
 especies=read(E/'especies.json');fis=read(E/'geometria_especies.json')
 clases=['conifera','frondosa','matorral','carrizo','tronco']
 lut=np.zeros((t['catalogo'],7))
 for j,u in especies.items():
  assert fis[j]['sha']==u['sha'] and fis[j]['vertices']==u['contacto']
  lut[int(j)]=[clases.index(u['tipo'])+1,u['caras'][0],u['caras'][-1],*u['centro'],fis[j]['caras']]
 sel=lut[filas[:,1],0]>0
 ids=filas[sel,1]
 assert len(ids)==t['vegetacion'] and len(np.unique(ids))==72
 assert all(int(np.bincount(ids,minlength=t['catalogo'])[int(j)])==u['cuenta']for j,u in especies.items())
 p=filas[sel,2:14].copy().view('<f4').astype(float)
 pivots=p[:,9:];pie=pivots.copy()
 for i in range(3):pie-=p[:,3*i:3*i+3]*lut[ids,3+i,None]
 xz=pie[:,::2];a,b=pivots[:,0],pivots[:,2]
 assert np.isfinite(pie).all()
 tree=cKDTree(xz)
 lista=np.flatnonzero((a>=0)&(a<12288)&(b>=0)&(b<12288))
 cel=(95-(b[lista]//128).astype(int))*96+(a[lista]//128).astype(int)
 with np.load(beta/'densidad.npz')as mat:
  for col,ind in [('vegetacion',None),('caras_cerca',1),('caras_lejos',2)]:
   v=np.bincount(cel,weights=None if ind is None else lut[ids[lista],ind],minlength=96**2)
   assert np.array_equal(mat[col].ravel(),v)
 print('Centros y caras',len(ids),len(lista),flush=True)
 with zipfile.ZipFile(O/'Baltic-Natural/Baltic-Plan.zip')as z:
  assert json.loads(z.read('sha256.json'))['mapa']==meta['mapa']
  base=leer_csv(z.read('02-Variantes.csv'));cat=leer_csv(z.read('08-Entorno.csv'))
  plano=json.loads(z.read('06-Plano-local.json'))
 assert len(cat)==len(base)==222 and plano['mundo']==ed['terreno']
 datos=[]
 for i,(l,k)in enumerate(zip(base,cat)):
  assert all(l[n]==k[n]for n in ('id','opcion','sector','nombre','x','z')) and int(k['radio_m'])==30
  pt=np.array([float(l[x].replace(',','.'))for x in ('x','z')])
  r={q:l[q] for q in ['id','nombre','tipo','opcion','sector','x','z','entrada','llegada_m','pendiente_acceso_pct','desnivel_local_m','pies_a_2_5_m_acceso']}
  if i%3==0:assert r['opcion']=='A'
  slices=tree.query_ball_point(pt,256.)
  dist=np.linalg.norm(xz[slices]-pt,axis=1)
  for size in (30,128,256):
   b=ids[slices][dist<=size]
   cod=lut[b,0].astype(int)-1
   t0=np.bincount(cod,minlength=5)
   if size==30:assert list(t0)==[int(k[x])for x in clases],(l['id'],l['opcion'],t0,[k[x]for x in clases])
   suf='_r'+str(size)+'m'
   r.update({'limite_del_mundo'+suf:'sí'if min(*pt,*(12288-pt))<size else 'no',
    'vegetacion'+suf:len(b),'arboles'+suf:int(t0[0]+t0[1]),'modelos'+suf:len(np.unique(b)),
    'caras_primer_lod'+suf:int(lut[b,1].sum()),'caras_ultimo_lod'+suf:int(lut[b,2].sum()),'caras_contacto'+suf:int(lut[b,6].sum())})
  datos.append(r)
 for g in range(0,len(datos),3):
  v=datos[g:g+3];assert len({u['id']for u in v})==1 and [q['opcion']for q in v]==list('ABC')
  for u in v:
   for c in ('vegetacion_r128m','caras_primer_lod_r128m','caras_ultimo_lod_r128m','caras_contacto_r128m','vegetacion_r256m'):
    u['diferencia_con_A_'+c]=u[c]-v[0][c]
   u['mapa']=ed['mapa']
 out=tabla(datos)
 r=leer_csv(out)
 assert len(r)==222 and [(q['id'],q['opcion'])for q in r]==[(q['id'],q['opcion'])for q in cat]
 f=put(beta/'Baltic-Carga.csv',out)
 with np.load(beta/'densidad.npz')as d:
  y,x=np.unravel_index(d['caras_cerca'].argmax(),(96,96));hot=[int(x*128+64),int(12288-y*128-64)]
  assert hot==[8512,5568]
  p=ids[lista[cel==int(y*96+x)]]
  modelos=Counter(p)
  top=[dict(modelo=especies[str(j)]['modelo'],copias=n,cerca=int(n*lut[j,1]),lejos=int(n*lut[j,2]))for j,n in modelos.items()]
  assert sum(u['cerca']for u in top)==int(d['caras_cerca'][y,x])
  top=sorted(top,key=lambda u:-u['cerca'])
 m=read(beta/'medidas.json')['visitas']
 t=min((dict(serie=g['visita'],paquete=g['paquete'],distancia=float(np.linalg.norm(np.array(q['xz_medido'])-hot)),**q)for g in m for q in g['puntos'] if 'actualizaciones_s'in q['cliente']),key=lambda z:z['distancia'])
 assert t['id']=='V11'and t['serie']=='D'and t['distancia']<6.2
 def mejor(q):return sorted(q,key=lambda u:-u['caras_primer_lod_r128m'])
 p0=[v for v in datos if v['opcion']=='A']
 sel=[v for v in p0 if v['tipo']in ('Ciudad','Cabecera')]
 assert len(p0)==74 and len(sel)==14
 estad=dict(referencia=ed['mapa'],mundo=ed['terreno'],csv=f.name,sha=sha(f),centros=len(p0),opciones=len(datos),mayor_128=mejor(p0)[:6],urbanos=mejor(sel),
           pinar=hot,especies=top,mas_cercana=t,vegetacion=len(ids),centros_en_mundo=len(lista),casos_limite=dict((str(k),sum(x['limite_del_mundo_r'+str(k)+'m']=='sí'for x in datos))for k in(30,128,256)))
 old=leer_csv((O/'Baltic-Carga.csv').read_bytes())
 assert len(old)==222
 for r1,r2 in zip(old,r):
  assert r1['mapa']=='60e570134a25d0bc3ffce8b25f862b6beb34424934391ee73ba7898ae614907e'and r2['mapa']=='45b4194cb9c007105e0502a8340b2062856494132639675005104f4aa0a03303'
  assert {**r1,'mapa':r2['mapa']}==r2
 save(E/'coste-local-N.json',estad)
 put(O/'Baltic-Natural'/f.name,out)
 print('Solapes y opciones',len(r),estad['casos_limite'],sha(f),flush=True)
 for q in (p0,sel):print([(v['nombre'],v['vegetacion_r128m'],v['caras_primer_lod_r128m'])for v in mejor(q)[:6]])
 print('Pinar',top[:3],round(t['distancia'],2))
if __name__=='__main__':calcular()
