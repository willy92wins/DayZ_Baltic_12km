from angulo51 import *
import importlib.util
def prepare(letter,route=None):
 spec=rec/'evidencia/H/revisita_h.py'
 assert sha(spec)=='e7c25f06e311e3a12cc49b91c92618e6c2ef66a1633e53222c2631b26a7bf17a'
 os.environ['PAS_HOME']=str(D);os.environ['ORIG15']=str(w/'reviews/baltic-cierre-20261215')
 entry=spec.read_text('utf8').replace("'Baltic-Recorrido.json'","'Baltic-Riberas51.json'")
 path=put(D/'visor_banco.py',entry.encode())
 import visor_banco as rv
 from cauceR import cambiar,bajo
 cambiar(bajo)
 order0=list(pending)
 first=['TREN','GIRO25','LECHO25','T102','ZALTO','ZPUNTA','ZGIRO','T104','T105','T106','T106B','ORER','ORE3','ORE4','SABA','SUYDA','LEMO2','O33','KING']
 selected=first+[k for k in order0 if k not in first]
 places=camino(selected)
 angles=[newangle('TDN',217.,6.35,236.),newangle('TDS',287.,-6.40,269.)]
 places.insert(1,angles[1]);places.insert(1,angles[0])
 if route:
  for key,x,z,u,y,v in (('AL25',12216.22,8177.47,12214.96,2.426,8170.68),('BA25',12154.8,8145.2,12159.28,2.40,8138.86)):
   places.append(dict(id=key,feet=anchor(x,z),target=[u,y,v],alts=[anchor(x+i,z+j)for i,j in [(-.29,.19),(.71,.02),(.08,.47)]]))
  places.extend(read(D/'otrosR.json'))
  lookup={u['id']:u for u in places}
  places=[lookup[k] for k in route]
 order=[u['id'] for u in places]
 assert len(order)==len(set(order))
 if route is None:assert set(pending)==set(order)-{'TDN','TDS'}
 fn='ruta'+letter+'.json'
 save(D/fn,places)
 rv.build(r'E:\codex-tmp\baltic-51-1612\publicar\R','visita'+letter,fn)
 d=D/('visita'+letter)
 p=read(d/'geo-views.json');v=read(p['mini']);q=read(D/"R"/'Baltic-Riberas51.json')
 assert sha(Path(p['archive']))==q['mapa'] and q['mundo']==v['graph']['wrp'] and q['archivos']==v['graph']['addons']
 assert all(abs(site['feet'][1]-anchor(*site['feet'][::2])[1])<.016 for site in v['mission']['views'])
 assert [row['id']for row in v['mission']['views']]==order and v['mission']['terminal']=='END;'+str(len(order))
 assert v['runtime']['closure']=='a90dc00941f207cbe55e5b5a08b6dd0772261cde982b4fcd00496cc6b8b3015a'
 print('visor',p['pin'],p['code'][:12],p['package'],order)
if __name__=='__main__':prepare(sys.argv[1],sys.argv[2:]or None)
