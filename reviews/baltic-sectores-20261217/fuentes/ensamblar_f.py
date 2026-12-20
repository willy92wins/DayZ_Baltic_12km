from ensamblar_e import *
def preparar_f(destino='F1',rapido='saba5',viales='viales2'):
 construir_e(destino,'D1','via2',rapido,'optima',viales,'E')
 a=D/'E1';b=D/destino
 assert sha(a/'reparto4.json')==sha(b/'reparto4.json')and sha(a/'baltic_trial.wrp')==sha(b/'baltic_trial.wrp')
 c=read(a/'copas.json');assert len(c['censo'])==222 and c['suma']+c['borde']==2560580
 enlazar(a/'copas.json',b/'copas.json')
 (b/'plano').mkdir(exist_ok=True)
 put(b/'plano/08-Entorno.csv',(a/'plano/08-Entorno.csv').read_bytes())
if __name__=='__main__':preparar_f(*sys.argv[1:])
