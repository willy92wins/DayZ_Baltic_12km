from balance51 import *
def relative_height(r):
 # Intercepto en las coordenadas XZ del coche, no en el centroide de la huella.
 p=r['pos']
 wheels=r['wheel']-p[:,None,:]
 x=wheels[:,:,[0,2]]
 A=np.concatenate((x,np.ones_like(x[:,:,:1])),axis=2)
 y=wheels[:,:,1,None]
 # Minimos cuadrados. Solo se usa cuando hay cuatro contactos.
 ok=r['contacts'].all(1)&(np.linalg.det(A.transpose(0,2,1)@A)>1.e-6)
 coef=np.full((len(A),3,1),np.nan)
 coef[ok]=np.linalg.pinv(A[ok])@y[ok]
 residual=(y-A@coef)[:,:,0]*1000
 return -coef[:,2,0]*1000,np.max(abs(residual),axis=1)
def analyze(let):
 if let=='G':
  log=before
  rows=[read(D/'anterior-G.json')['referencia']]
 else:
  folder=D/('rodaje'+let);key=read(folder/'geo-drive.json')['pin'][:12];log=folder/('short-drive-'+key)/read(folder/('mini-'+key+'.json'))['mission']['log']
  doc=read(D/('K2' if let=='K'else let)/('conduccion-'+let+'.json'))
  assert doc['registro']==sha(log)
  rows=doc['casos']
 for case0 in rows:
  k=case0['caso']
  r=records(log,k);z=series(r)
  h,res=relative_height(r)
  inside=(z['s']>cx.min()-22.)&(z['s']<cx.max()+22.)
  assert np.isfinite(h[inside]).all()and case0['continuo']
  assert len(case0['traza'])==sum(inside)
  for t,j in zip(case0['traza'],np.flatnonzero(inside)):
   assert abs(t['height']-z['height'][j])<.00001
   t.update(contactPlane=round(h[j],6))
  for rec in case0['pasos']:
   for span in (rec,*rec['partes']):
    l,hi=span['tramo']
    loc=(z['s']-cx[np.argmin(abs(cx-rec['s']))])*(-1 if case0['inverso']else 1)
    m=(loc>=l)&(loc<=hi)
    assert m.sum()==span['n'] and abs(np.ptp(z['height'][m])-span['vertical_mm'])<.0001
    span.update(plano_mm=round(float(np.ptp(h[m])),4),no_coplanar_mm=round(float(max(res[m])),4))
  print(let,k,[(b['vertical_mm'],b['plano_mm'],b['partes'][1]['plano_mm'],b['no_coplanar_mm'])for b in case0['pasos']])
 if let=='G':return rows[0]
 return doc
def main():
 a=analyze('G');k=analyze('K');m=analyze('M')
 for doc in (k,m):
  assert doc['referencia']['caso']==a['caso']
  doc.update(referencia=a,unidades=dict(vertical_mm='Rango entre la cota del coche y la media de las cuatro ruedas, afectado por el desfase longitudinal de los apoyos en pendientes.',plano_mm='Rango entre la cota del coche y el plano local de contacto evaluado en su misma posición XZ. Ajuste por mínimos cuadrados en cada muestra. No mide la altura de un escalón.',contactPlane='Diferencia entre cotas de vehículo y plano bajo su origen, en mm.',no_coplanar_mm='Máximo residuo absoluto de la cota de una rueda respecto al plano de ajuste de las cuatro.'))
 save(D/'M/rodaje-plano-K.json',k)
 save(D/'M/rodaje-plano-M.json',m)
if __name__=='__main__':main()
