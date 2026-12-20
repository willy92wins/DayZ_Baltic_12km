"""Proyección de los vecinos efectivamente presentes y de las rutas a escala local."""
from solar_base import *
def medir(k,w):
 a=actual(k,w,read(FASE/'evidencia/cambios.json'))
 rad=sh.Point(MAT[k][9::2])
 allobj={r['id']:r for r in a.values()if r['vis'].distance(rad)<80}
 muestra=w.obj[np.isin(w.obj['ids'],list(allobj))]
 assert len(muestra)==len(allobj)
 res={}
 for v in muestra:
  u=allobj[v['ids']]
  assert np.array_equal(u['m'],v['matrix'])and u['path']==w.n[v['model']]
  fol={key:convertir(k,u[key]).wkb_hex for key in ('vis','paso','geo')}
  res[u['ref']]=dict(**fol,z=u['min']-MAT[k][10],tope=u['max']-MAT[k][10],ref=u['ref'],id=u['id'],nombre=u['path'],tipo=u['tipo'],m=u['m'])
 p=read(FASE/'evidencia/lugares.json')[k];rit={s:dict(p=dentro(k,r['xz']),r=r['radio'])for s,r in p['itinerarios'].items()}
 sem=read(FASE/'evidencia/tomas.json')
 cam={j:dict(p=dentro(k,np.array(s['pies'])[::2]),y=s['pies'][1]-MAT[k][10],mira=dentro(k,np.array(s['foco'])[::2]))for j,s in sem['fotos'].items()if sem['etiquetas'][j]['zona']==k and not sem['etiquetas'][j]['sitio']['support']}
 save(DAT/(k+'.json'),dict(piezas=res,rutas=rit,cam=cam))
 print(k,len(res),len(rit),'puntos',list(cam))
def main():
 w=ens.Mundo(MAPA)
 assert code(w.buf)==OLD['mundo']
 for k in IDS:medir(k,w)
if __name__=='__main__':main()
