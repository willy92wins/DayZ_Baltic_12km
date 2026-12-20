from angulo51 import *
import importlib.util
def prepare(letter,route=None):
 spec=rec/'evidencia/H/revisita_h.py'
 assert sha(spec)=='e7c25f06e311e3a12cc49b91c92618e6c2ef66a1633e53222c2631b26a7bf17a'
 os.environ['PAS_HOME']=str(D);os.environ['ORIG15']=str(w/'reviews/baltic-cierre-20261215')
 entry=spec.read_text('utf8').replace("'Baltic-Recorrido.json'","'Baltic-Riberas51.json'")
 path=put(D/'visor_banco.py',entry.encode())
 import visor_banco as rv
 from sBrazos import cambios
 from sOjos import evalua
 cambios()
 assert letter=='S' and not route
 pre=read(D/'camarasS.json')
 places=pre['entrada']
 serie=next(v for v in places if v['id']=='T102')
 serie['alts'][-1]=anchor(11295.75,6599.72)
 assert max(evalua(serie))<.003
 assert len(places)==31 and all(max(v)<.003 for k,v in pre['altura'].items()if k!='T102')
 order=[v['id'] for v in places]
 assert len(set(order))==len(order)
 fn='ruta'+letter+'.json'
 save(D/fn,places)
 rv.build(r'E:\codex-tmp\baltic-51-1612\publicar\S','visita'+letter,fn)
 d=D/('visita'+letter)
 p=read(d/'geo-views.json');v=read(p['mini']);q=read(D/"S"/'Baltic-Riberas51.json')
 assert sha(Path(p['archive']))==q['mapa'] and q['mundo']==v['graph']['wrp'] and q['archivos']==v['graph']['addons']
 assert all(abs(site['feet'][1]-anchor(*site['feet'][::2])[1])<.016 for site in v['mission']['views'])
 assert [row['id']for row in v['mission']['views']]==order and v['mission']['terminal']=='END;'+str(len(order))
 assert v['runtime']['closure']=='a90dc00941f207cbe55e5b5a08b6dd0772261cde982b4fcd00496cc6b8b3015a'
 print('visor',p['pin'],p['code'][:12],p['package'],order)
if __name__=='__main__':prepare(sys.argv[1],sys.argv[2:]or None)
