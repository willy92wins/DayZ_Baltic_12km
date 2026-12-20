"""Une la marcha del edificio y el piso de las vías ya compilados en el mismo perfil."""
from ensayo import *
def medir():
 nativo=EXT/'nativo02'
 inf=read(nativo/'paso.json')
 actual=read(EXT/'entrega03/Baltic-Moskovski.json')
 caminos=read(EXT/'nativoVias03/transito.json')
 tabla=actual['pbo'][PBO]['recursos']
 assert tabla[LOC+'/'+MOD+'.p3d']==inf['odol']==sha(nativo/'native/output'/(MOD+'.p3d'))
 for n,d in caminos['modelos'].items():assert d['nuevo']==tabla['rail/'+n+'.p3d']
 l=sh.LineString(RUTA_PIE)
 q=sh.get_coordinates(sh.line_interpolate_point(l,np.arange(0,l.length,.04)))
 h,t,idx=terrenos(q,nativo)
 delta=abs(np.diff(h))
 segmentos=[int(v)for v,_ in itertools.groupby(idx)]
 assert len(h)==inf['muestras'] and h[-1]>.32
 assert {0,1,2,3}<=set(segmentos) and segmentos[-1]==2 and segmentos.index(1)<segmentos.index(3)
 assert delta.max()<.011 and max(abs(h[(q[:,0]>-18.49)&(q[:,1]>-6.49)]-.075))<.0001
 r=dict(mapa=actual['mapa'],mundo=actual['mundo'],modelos={k:v for k,v in tabla.items() if k.endswith('.p3d')},muestras=len(q),largo_m=l.length,orden=[['terreno','edificio','andén','tarima','balasto'][v]for v in segmentos],paso_m=.04,delta_max_m=delta.max(),delta_antes_m=inf['max_delta_04'],donde=q[np.argmax(delta)],centro_acceso=caminos['tarima'][4])
 print({k:v for k,v in r.items()if k!='modelos'})
 save(E/'continuidad.json',r)
if __name__=='__main__':medir()
