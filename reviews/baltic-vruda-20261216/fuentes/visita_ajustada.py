from base import *
import importlib.util
def prepare(letter,route=None):
 spec=Rx/'evidencia/H/revisita_h.py'
 assert sha(spec)=='e7c25f06e311e3a12cc49b91c92618e6c2ef66a1633e53222c2631b26a7bf17a'
 os.environ['PAS_HOME']=str(D);os.environ['ORIG15']=str(w/'reviews/baltic-cierre-20261215')
 entry=spec.read_text('utf8').replace("'Baltic-Recorrido.json'","'Baltic-Vruda.json'")
 path=put(D/'visor_banco.py',entry.encode())
 import visor_banco as rv
 current=read(O/'Baltic-Recorrido-Fotos/indice.json')
 indexed={t['id']:t['frames'][0] for t in current['items']}
 sites={r['id']:r for x in ('X','Y','F')for r in read(Rx/('fuentes/ruta'+x+'.json'))}
 point=indexed['TPUENTE']
 def anchor(x,z):return [float(x),float(alturas(np.array(x),np.array(z))),float(z)]
 x,y,z=point['feet']
 ground_pos=anchor(x,z)
 assert abs(ground_pos[1]-(y-.2))<.002
 sites['TPUENTE']=dict(id='TPUENTE',feet=ground_pos,target=point['target'],alts=[anchor(x-.26,z+.14),anchor(x-.64,z-.13),anchor(x-.84,z+.54)])
 order=route or ['LAGE','VR1','VR2','MSH','CHN','CHS','ORET','OREV','LAGN','TPUENTE']
 for k in order:
  f=indexed[k];q=sites[k];v=np.array(q['feet'])-f['feet']
  assert abs(v[::2]).max()<.09 and abs(np.array(q['target'])-f['target']).max()<.05,(k,v)
 fn='ruta'+letter+'.json'
 save(D/fn,[sites[k] for k in order])
 rv.build(letter,'visita'+letter,fn)
 d=D/('visita'+letter)
 p=read(d/'geo-views.json');v=read(p['mini']);q=read(D/letter/'Baltic-Vruda.json')
 assert sha(Path(p['archive']))==q['mapa'] and q['mundo']==v['graph']['wrp'] and q['archivos']==v['graph']['addons']
 assert all(abs(site['feet'][1]-anchor(*site['feet'][::2])[1])<.016 for site in v['mission']['views'])
 assert [row['id']for row in v['mission']['views']]==order and v['mission']['terminal']=='END;'+str(len(order))
 assert v['runtime']['closure']=='a90dc00941f207cbe55e5b5a08b6dd0772261cde982b4fcd00496cc6b8b3015a'
 print('visor',p['pin'],p['code'][:12],p['package'],order)
if __name__=='__main__':prepare(sys.argv[1],sys.argv[2:]or None)
