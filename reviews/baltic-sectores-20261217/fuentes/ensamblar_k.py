from ensamblar_g import *
def preparar_k():
 base=D/'J1';root=D/'K1';root.mkdir(exist_ok=True)
 s=D/'vuelta';mundo=read(s/'wrp.json');prev=read(base/'wrp.json')
 assert sha(D/'traspaso-vuelta.sha256')=='b05a5d709a34cd926b4b1ac61d62e6be4e789a8a2ceac3a78345bad414d5e734'
 assert mundo['wrp']==sha(s/'baltic_trial.wrp')=='d5107b576e4ae63c00c2624bcb968d9bd957a0d5688911ae88a572664603b219'
 tc=read(s/'control_terreno.json');ctl=read(s/'control_cauces.json')
 assert tc['despues']==mundo['wrp']and tc['padre']==prev['wrp'] and tc['nodos']==43
 assert tc['solares']['n']==222 and tc['accesos']['minimo']>65 and tc['rocas']['n']==4
 assert ctl['contacto']['ancho_min']>2. and ctl['muestras_material']=={'en_cauce':446,'altas':0}
 assert read(s/'fisica.json')['warnings']==0
 for n in ('altura_prueba.npy','baltic_trial.wrp','wrp.json'):enlazar(s/n,root/n)
 a=read(base/'acabado.json')
 a.update(pliussa='vuelta',piel='optima3',prueba='K',base=read(base/(pack+'.json'))['mapa'])
 save(root/'acabado.json',a)
 for n in ['ribera.json','arbolado.json','vegetacion.npz','reubicadas_validas.json','perfiles.json','litoral.json','densidad.npz','llegadas5.json','ajuste_arcen.json','asientos.json','raices.json','lineas.json','reparto5.json','copas.json']:enlazar(base/n,root/n)
 perf=read(base/'rendimiento.json');assert perf['fuente']==tc['padre']and perf['cola_verificada']==tc['cola']
 perf.update(fuente=mundo['wrp'],cola_verificada=tc['cola'])
 save(root/'rendimiento.json',perf)
 put(root/'plano/08-Entorno.csv',(base/'plano/08-Entorno.csv').read_bytes())
 print('Listo K',mundo['wrp'],a,flush=True)
if __name__=='__main__':preparar_k()
