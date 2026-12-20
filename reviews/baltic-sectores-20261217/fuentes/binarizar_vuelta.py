from tramo_pliussa import *
from releer_sur import *
def generar_alto(src='p_cauce',out='vuelta',col='sol_cauce'):
 base=D/src;raiz=D/out;sol=D/col
 o=Vuelta()
 tx=read(base/'texturas.json')
 t=np.load(base/'altura_prueba.npy');q=np.load(base/'Pliussa-fuente.npz')
 piezas=dict(modelo(base,o,t,q['v'],q['a'],q['r']))
 assert len(piezas)==8 and all('pasarela'not in p for p in piezas.values())
 datos=dict(compiler=binhash,objetos=piezas,control=read(base/'puntos.json'))
 save(base/'fuentes.json',datos)
 if not (base/'native.log').exists():compilador(base)
 for n,pin in tx['archivos'].items():
  b=(base/'project'/n).read_bytes();assert code(b)==pin;put(raiz/'project'/n,b)
 for p in (base/'pesos').glob('*.png'):put(raiz/'pesos'/p.name,p.read_bytes())
 for n in ('Pliussa-fuente.npz','texturas.json'):put(raiz/n,(base/n).read_bytes())
 for n,f in list(piezas.items()):
  q=sombras(base,raiz,sol,n,f)
  datos['objetos'][n]=q
  put(raiz/'agrupaciones'/(n+'.npz'),(sol/(n+'.npz')).read_bytes())
 save(raiz/'fuentes.json',datos)
 if not (raiz/'native.log').exists():compilador(raiz)
 print('Nativos',len(piezas),flush=True)
 if not (raiz/'obra.json').exists():revision(raiz.name,base.name,sol.name)
