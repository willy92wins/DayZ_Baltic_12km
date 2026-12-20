from relectura_z import *
from paquete_z import run
from visor_rel_z import preparar
import revisita_x as rv
def ejecutar():
 root=D/'acabado';root.mkdir(exist_ok=True)
 serie=['bancosY','finos2','curvasZ','lagoZ']
 for fn in ['baltic_trial.wrp','edicion.npz','terreno.json']:
  f=D/'cauces'/fn;g=root/fn
  if not g.exists():os.link(f,g)
  assert f.samefile(g)
 if not (root/'lectura.json').is_file():repasar(root,serie)
 if not (root/'Baltic-Recorrido.json').is_file():run('acabado',serie+['panelZ'])
 assert len(read(root/'grupo.json'))==22
 if not (D/'visitaF').exists():
  lugares=[r for r in read(D/'rutaY.json') if r['id']in ('VR1','ORET','LAGE')]
  assert len(lugares)==3
  save(D/'rutaF.json',lugares);rv.P=D;rv.build('acabado','visitaF','rutaF.json')
 preparar(root,serie)
if __name__=='__main__':ejecutar()
