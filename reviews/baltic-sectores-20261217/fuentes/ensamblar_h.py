from ensamblar_g import *
def preparar_h(tag='H1',padre='G1',rapido='saba8',arroyos='cauces4',piel='optima'):
 base=D/padre;root=D/tag;root.mkdir(exist_ok=True)
 s=D/rapido;montaje=D/arroyos
 orig=read(base/'acabado.json');caj=D/orig['rapido']
 conf=read(base/'wrp.json')
 for n in ('altura_prueba.npy','baltic_trial.wrp','wrp.json'):enlazar(base/n,root/n)
 assert conf['wrp']==sha(root/'baltic_trial.wrp')=='2ddab3b0e4a27353047b4425f6dfc2ad1716781e8569115e0b57bb78d4796cb9'
 top=read(montaje/'control_terreno.json')
 assert top['despues']==conf['wrp']and len(read(montaje/'uniformidad.json')['modelos'])==21
 assert sha(caj/'terreno.npy')==sha(s/'terreno.npy')
 mod=read(s/'cambio.json')
 assert mod['agua_invariable']==mod['contacto_invariable']==3890 and mod['roca_invariable']==2200 and not sum(mod['protecciones'].values())
 assert mod['distancia_al_eje_m']>2.65 and mod['cambio_base_raiz']==0
 rib=read(base/'ribera.json');rib.update(carpeta=rapido,modelo=read(s/'obra.json'),control_c=mod['nivel'],anterior=(caj.name if caj!=s else rib['anterior']),cambio=mod)
 rib['eje']['ancho_a_20cm']=min(g['paso_min']for g in next(iter(rib['modelo']['objetos'].values()))['paso'])
 assert min(g['calado']for g in rib['control_c'])==rib['eje']['minimo']
 save(root/'ribera.json',rib)
 orig.update(piel=piel,cauces=arroyos,rapido=rapido,prueba=tag[0],base=read(base/(pack+'.json'))['mapa']);save(root/'acabado.json',orig)
 for n in ['arbolado.json','vegetacion.npz','reubicadas_validas.json','perfiles.json','litoral.json','densidad.npz','llegadas4.json','ajuste_arcen.json','asientos.json','raices.json','lineas.json','reparto4.json','copas.json','rendimiento.json']:enlazar(base/n,root/n)
 if piel==read(base/'acabado.json')['piel']:
  for n in ('carta.jpg','carta.webp'):enlazar(base/n,root/n)
 put(root/'plano/08-Entorno.csv',(base/'plano/08-Entorno.csv').read_bytes())
 print('Listo',tag,conf['wrp'],orig)
if __name__=='__main__':preparar_h(*sys.argv[1:])
