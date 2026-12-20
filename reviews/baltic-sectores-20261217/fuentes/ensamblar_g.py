from comun import *
import csv
def enlazar(p,q):
 assert p.is_file()and p.parent.parent==D and q.parent.parent==D
 if not q.exists():os.link(p,q)
 assert q.samefile(p)
def plano_final(base,root):
 lots=read(base/'reparto4.json');ajuste=read(E/'ajuste_P23.json')
 ficha=next(x for x in lots if x['id']=='P23')
 assert ficha['p']==ajuste['original']
 ficha.update(ajuste['propuesta'])
 pos=np.asarray([u['p']for u in lots]);dd,k=cKDTree(pos).query(pos,2)
 for j,u in enumerate(lots):
  u['siguiente']=lots[k[j,1]]['nombre'];u['separacion']=round(dd[j,1],1)
 assert min(dd[:,1])>75.
 save(root/'reparto4.json',lots)
 c=read(base/'copas.json')
 assert c['censo']['P23A']==ajuste['antes'] and c['grupos']==ajuste['grupos']
 c['censo']['P23A']=ajuste['despues']
 save(root/'copas.json',c)
 with (base/'plano/08-Entorno.csv').open('r',encoding='utf-8-sig',newline='')as f:rows=list(csv.DictReader(f,delimiter=';'))
 fila,=[r for r in rows if r['id']=='P23'and r['opcion']=='A']
 assert [int(fila[g])for g in c['grupos']]==ajuste['antes'] and len(rows)==len(c['censo'])==222
 fila['x'],fila['z']=[str(x).replace('.',',')for x in ficha['p']]
 fila.update(dict(zip(c['grupos'],ajuste['despues'])))
 def valor(s):return float(s.replace(',','.'))
 for r in rows:
  lot=next(x for x in lots if x['id']==r['id'])
  opt=[lot,*lot['variantes']]['ABC'.index(r['opcion'])]
  assert [valor(r[z])for z in ('x','z')]==opt['p']
  assert [int(r[g])for g in c['grupos']]==c['censo'][r['id']+r['opcion']]
 buf=io.StringIO(newline='');w=csv.DictWriter(buf,fieldnames=list(rows[0]),delimiter=';',lineterminator='\r\n')
 w.writeheader();w.writerows(rows)
 put(root/'plano/08-Entorno.csv',buf.getvalue().encode('utf-8-sig'))
 print(fila['id'],ficha['p'],ficha['desnivel'],ficha['agua'])
def preparar_g(tag='G1',padre='F1',rapido='saba6',arroyos='cauces3'):
 base=D/padre;root=D/tag;root.mkdir(exist_ok=True)
 s=D/rapido;montaje=D/arroyos
 orig=read(base/'acabado.json');caj=D/orig['rapido']
 conf=read(montaje/'wrp.json')
 for n in ('altura_prueba.npy','baltic_trial.wrp','wrp.json'):enlazar(montaje/n,root/n)
 assert conf['wrp']==sha(root/'baltic_trial.wrp')
 top=read(montaje/'control_terreno.json')
 assert top['padre']==read(base/'wrp.json')['wrp']and top['despues']==conf['wrp']
 for n in ('control.json','salida.npz','terreno.npy','texturas.json'):assert sha(caj/n)==sha(s/n)
 enlazar(caj/'arena.npz',s/'arena.npz')
 rib=read(base/'ribera.json');rib.update(carpeta=rapido,modelo=read(s/'obra.json'))
 save(root/'ribera.json',rib)
 orig.update(cauces=arroyos,rapido=rapido);save(root/'acabado.json',orig)
 for n in ['arbolado.json','vegetacion.npz','reubicadas_validas.json','perfiles.json','litoral.json','densidad.npz','llegadas4.json','ajuste_arcen.json','asientos.json','raices.json','lineas.json']:enlazar(base/n,root/n)
 plano_final(base,root)
 perf=read(base/'rendimiento.json');assert perf['fuente']==top['padre']
 perf.update(fuente=conf['wrp'],cola_verificada=top['cola'])
 save(root/'rendimiento.json',perf)
 print('Listo',tag,conf['wrp'],orig)
if __name__=='__main__':preparar_g(*sys.argv[1:])
