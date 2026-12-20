"""Mantener intactos el extremo del tablero y los seis triángulos de terreno de su margen."""
from barrio20 import *
def estribo():
 p=read(Z/'verde07/obra.json');h,c=alturas()
 assert p['piezas']==LOTE and p['lote']==sha(Z/LOTE/'piezas.json')
 ctrl=H.copy()
 for i,j,yy,y in p['nodos']:
  assert yy==H[i,j];ctrl[i,j]=y
 assert code(ctrl.tobytes())==p['terreno']
 assert np.argwhere(ctrl!=h).tolist()==[[2047-6918//6,2316//6]]
 assert H[2047-6918//6,2316//6]==h[2047-6918//6,2316//6]
 tr=componer()
 for a,b in zip(p['nuevos'],tr.objs,strict=True):
  assert a['ref']==b['ref'] and a['sha']==b['sha'] and np.array_equal(a['matrix'],b['matrix']),a['ref']
 p['control_ampliado']='amplio07';p['terreno']=code(h.tobytes());p['cotas']=c
 p['nodos']=[q for q in p['nodos']if q[:2]!=[2047-6918//6,2316//6]]
 assert len(p['nodos'])==np.count_nonzero(h!=H)
 save(Z/'verde08/obra.json',p)
 print(len(p['nodos']),len(p['nuevos']),p['terreno'])
if __name__=='__main__':estribo()
