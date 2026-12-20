from contacto_litoral import *
import visor_fluido as vf
def revision():
 t=np.load(D/'O1/altura_prueba.npy');a=np.load(D/'N1/altura_prueba.npy')
 ruta=read(D/'rutaN1.json')
 assert code(t.tobytes())==read(D/'O1/wrp.json')['alturas']
 for site in ruta:
  for punto in [site['feet'],*site['alts']]:
   q=np.array(punto)[None,::2]
   y=float(tierra(a,q)[0])
   n=float(tierra(t,q)[0])
   assert abs(punto[1]-y)<1.e-5 and abs(n-y)<.09 and n>1.15
   punto[1]=round(n,6)
 print([(v['id'],v['feet'])for v in ruta],flush=True)
 save(D/'rutaO1.json',ruta)
 put(D/'rutaO1-sitios.json',(D/'rutaN1-sitios.json').read_bytes())
if __name__=='__main__':
 revision()
 if 'construir'in sys.argv:
  assert vf.perfil.count("'V29')")==1
  vf.perfil=vf.perfil.replace("'V29')","'V29','V30','V31','V32','V33','V34')")
  vf.construir('O1','visitaO','rutaO1.json')
