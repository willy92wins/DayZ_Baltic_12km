from revision_c import enlazar
from saba_emboque import *
def arena(via):
 t=np.load(C/'hv.npy')
 with np.load(via/'salida.npz')as u:
  q,idx=red(4782,4824,5352,5406,.0625);ya=suelo(q,t)
  def top(name):
   f=Plano(u[name])
   return np.hstack([f.top(x)for x in np.array_split(q,18)])
  seco=np.maximum(ya,top('grava'))
  wet=np.maximum(.85,top('vista'))>seco
  pts=q[wet].astype('f')
  if (via/'arena.npz').is_file():assert np.array_equal(np.load(via/'arena.npz')['p'],pts)
  else:np.savez_compressed(via/'arena.npz',p=pts)
def construir_e(tag,base0,via,rapido,piel,calles,origen):
 base=D/base0;root=D/tag;root.mkdir(exist_ok=True)
 obra=D/rapido
 arena(obra)
 a=read(base/'ribera.json');c=read(obra/'control.json');meta=read(obra/'obra.json')
 assert np.array_equal(np.load(base/'altura_prueba.npy'),np.load(obra/'terreno.npy'))
 e0=next(iter(meta['objetos'].values()))
 a.update(carpeta=rapido,anterior=a['carpeta'],modelo=meta,control_c=c,eje=dict(muestras=min(q['control']for q in c),minimo=min(q['calado']for q in c),ancho=min(q['ancho']for q in c),ancho_a_20cm=min(x['paso_min']for x in e0['paso']),niveles=[q['nivel']for q in c]),huella_antes_de_cantos=a.pop('agua'))
 save(root/'ribera.json',a)
 save(root/'acabado.json',dict(via=via,piel=piel,rapido=rapido,viales=calles,base=read(base/(pack+'.json'))['mapa'],prueba=origen))
 for n in ['baltic_trial.wrp','wrp.json','arbolado.json','vegetacion.npz','reubicadas_validas.json','perfiles.json','litoral.json','rendimiento.json','densidad.npz','reparto4.json','llegadas4.json','altura_prueba.npy','ajuste_arcen.json','asientos.json','raices.json','lineas.json']:enlazar(base/n,root/n)
 assert sha(root/'baltic_trial.wrp')==read(base/(pack+'.json'))['mundo']
 print('listo',root,a['eje'],flush=True)
if __name__=='__main__':construir_e('E1','D1','via2','saba4','optima','viales1','D')
