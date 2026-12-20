from pasos_k import *
def medir():
 n='K01'
 datos={}
 for o in read(DAT/'superficies.json'):
  if o['id'] not in (19395612,19395613,19395614,19395615):continue
  rb,w=huellas(dict(nombre=o['path'],m=np.asarray(o['matriz']),id=o['id']))
  for k,q in w.items():
   p=q.copy();p[:,:,:2]=taller('K01',p[:,:,:2])
   datos[str(o['id'])+'_'+k]=p
  if o['id'] in (19395613,19395614):
   print(o['id'])
   r=np.unique(datos[str(o['id'])+'_paso'].reshape(-1,3),axis=0)
   for sel in (r[:,1]>-13,r[:,1]<-13):
    d=r[sel]
    print(d.round(4).tolist(),(d[:,2]-cota(calle(n,d[:,:2]))).round(3))
 obra=read(Z/'terreno4/obra.json')
 r=next(u for u in obra['nuevos'] if u['ref']=='P001');t=np.array(r['matrix'])
 nn=r['path'];ml,z=leer(nn);l=ml.lods[0]
 pp=vertices(l,np.zeros(3))@t[:9].reshape(3,3)+t[9:]
 local=pp[:,[0,2,1]];local[:,:2]=taller(n,local[:,:2])
 for sec in l.sections:
  tx=Path(l.textures[sec.texture_index].replace(chr(92),'/')).name
  s=sec.get_face_indices(l.faces)
  p=local[np.array([j for i in s for j in l.faces[i].vertex_indices])]
  print(tx,len(s),p.min(0).round(2),p.max(0).round(2))
 print('Resumen LOD1',[(u,x['niveles'][0]['vertices'])for u,x in read(Z/'entrega4/niveles.json')['detalle'].items()])
 print('Capa previa',ANT['capas'].keys())
 buf=io.BytesIO();np.savez(buf,**datos);grabar(DAT/'calzada_k.npz',buf.getvalue())
if __name__=='__main__':medir()
