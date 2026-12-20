from sOrillasODOL import *
import contrastR
def assemble():
 cambios()
 contrastR.huellas()
 rec=read(root/'comparado.json')
 dif={};new=[]
 for k in ('Ssu2','Sb','Sc','Sd'):
  u=D/k
  if k=='Ssu2':
   v={f.stem:read(f)for f in sorted((u/'verificadosODOL').glob('*.json'))}
   save(u/'comparado.json',v)
  else:v=read(u/'comparado.json')
  assert len(v)=={'Ssu2':4,'Sb':43,'Sc':24,'Sd':14}[k]
  for a,r in v.items():
   i=int(a)
   assert a not in dif
   dif[a]=k
   assert i==r['id'] and r['antes']==code(data(model(i)))
   assert r['modelo']==nombre(i)
   if a in catR['modelos']:
    item0=catR['modelos'][a]
    assert r['modelo']==item0['modelo'] and r['prefinal']==item0['despues']
    if 'fuenteR'in r:assert r['fuenteR']==item0['fuente']
   else:new.append(i)
   n=Path(r['modelo']).name
   for folder,pin in [('native/output','despues'),('project/tramos','mlod')]:
    src=u/folder/n
    assert sha(src)==r[pin]
    enlace(src,S/folder/n)
   if k!='Sd':enlace(ed[i],S/f'geo/{i}.npz')
   rec[a]=r
 print(len(rec),'total',len(new),'nuevas en edición',len(dif),'trabajadas',flush=True)
 assert len(rec)==229 and len(new)==49 and len(dif)==85
 assert len(set(r['modelo']for r in rec.values()))==len(rec)
 for a,r in rec.items():
  if a in dif:continue
  p='native/output/'+Path(r['modelo']).name
  assert sha(root/p)==r['despues']==catR['modelos'][a]['despues']
  assert r['mlod']==catR['modelos'][a]['fuente']
  enlace(root/p,S/p)
 save(S/'modificados.json',dif);save(S/'comparado.json',rec)
 for n in ('despeje','rodadura-L','colision-L','surcos','controlR','orlas','compatibilidad','orillasR','orlasR','compatibilidadR'):
  enlace(root/f'{n}.json',S/f'{n}.json')
 r=read(S/'compatibilidadS.json')
 assert r['mundo_S']==sha(S/'baltic_trial.wrp') and r['alturas_en_los_cruces_identicas'] and r['cruces']==17
 pins=r['piezas_identicas']
 assert set(pins).isdisjoint(dif) and len(pins)==121
 assert min(p[2]for p in r['distancia_a_los_nodos_nuevos_S'])>2000.
 for a,value in pins.items():
  assert value==(sha(S/'native/output'/Path(nombre(int(a))).name)if a in rec else code(data(nombre(int(a)))))
 r['serie']=dif
 r['cambios_en_contacto_accesos']=0
 r['caras_accesos_verificadas']=[sum(r['comparado_con_R'][j][1] for r in read(D/'Sd/comparado.json').values())for j in range(3)]
 save(S/'invariantesS.json',r)
 q=read(root/'rios.json')
 q.update(antes_S=sha(root/'rios.json'),orillas_S=read(S/'orillasS.json'),suyda_S=read(D/'Ssu2/prueba.json'),meandros_S=read(D/'Sb/resumen.json'),cantos_S=read(D/'Sb/cantos.json'))
 assert all(not site[h]['avisos'] for site in q['orillas_S'].values()for h in ('vista','contacto'))
 save(S/'rios.json',q)
if __name__=='__main__':assemble()
