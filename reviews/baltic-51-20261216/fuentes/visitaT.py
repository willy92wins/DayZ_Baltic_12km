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
 import tLeer, sOjos
 sOjos.orilla=tLeer.nuevaT
 sOjos.otrosS=tLeer.cerca
 assert letter=='T'and not route
 a={p['id']:p for l in ('R','S')for p in read(D/f'ruta{l}.json')}
 r={p['id']:p for p in read(D/f'rutaR.json')}
 # Desde el sur del Orédezh, con una pequeña separación lateral para ver la entrada y el cauce inferior.
 u=r['OA']
 q=anchor(7506.39,6651.95)
 a['OA']={**u,'feet':q,'alts':[anchor(x,z)for x,z in [(7506.16,6651.95),(7506.39,6652.41),(7506.16,6652.18)]]}
 selection=['ZS','ZT','ZPUNTA','ZALTO','ZLADO','KR','KUREYA','SB','SABA','TI','TN','COMUNA','TO','TOS1','OA']
 places=[a[k]for k in selection]
 info={b['id']:evalua(b) for b in places}
 bad={k:v for k,v in info.items()if max(v)>.003}
 assert not bad,bad
 save(D/'camarasT.json',dict(entrada=places,altura=info))
 if not(D/'T/Baltic-Riberas51.json').exists():return
 order=[v['id'] for v in places]
 assert len(set(order))==len(order)
 fn='ruta'+letter+'.json'
 save(D/fn,places)
 rv.build(r'E:\codex-tmp\baltic-51-1612\publicar\T','visita'+letter,fn)
 d=D/('visita'+letter)
 p=read(d/'geo-views.json');v=read(p['mini']);q=read(D/"T"/'Baltic-Riberas51.json')
 assert sha(Path(p['archive']))==q['mapa'] and q['mundo']==v['graph']['wrp'] and q['archivos']==v['graph']['addons']
 assert all(abs(site['feet'][1]-anchor(*site['feet'][::2])[1])<.016 for site in v['mission']['views'])
 assert [row['id']for row in v['mission']['views']]==order and v['mission']['terminal']=='END;'+str(len(order))
 assert v['runtime']['closure']=='a90dc00941f207cbe55e5b5a08b6dd0772261cde982b4fcd00496cc6b8b3015a'
 print('visor',p['pin'],p['code'][:12],p['package'],order)
if __name__=='__main__':prepare(sys.argv[1],sys.argv[2:]or None)
