from relectura_z import *
from paquete_z import run
from visor_rel_z import preparar
import revisita_x as rv
def ejecutar():
 root=D/'recodos';root.mkdir(exist_ok=True)
 serie=['bancosY','finos2','curvasZ']
 for fn in ['baltic_trial.wrp','edicion.npz','terreno.json']:
  f=D/'cauces'/fn;g=root/fn
  if not g.exists():os.link(f,g)
  assert f.samefile(g)
 if not (root/'lectura.json').is_file():repasar(root,serie)
 if not (root/'Baltic-Recorrido.json').is_file():run('recodos',serie+['panelZ'])
 assert len(read(root/'grupo.json'))==22
 if not (D/'visitaZ').exists():
  lugares=[r for r in read(D/'rutaY.json') if r['id']in ('VR1','ORET','LAGE')]
  assert len(lugares)==3
  save(D/'rutaZ.json',lugares);rv.P=D;rv.build('recodos','visitaZ','rutaZ.json')
 preparar(root,serie)
if __name__=='__main__':ejecutar()
