"""Suelo seco bajo las casas y una senda angosta de tierra pisada, con bordes irregulares."""
from obra_b import *
import suelo20 as so
from huellas20 import teselas
COLORES={'parque':[101,91,75],'mercado':[105,92,72],'lago':[109,99,81],'alto':[102,93,76],'costa':[116,103,84],'bosque':[85,75,60],'huerto':[96,82,61],'tren':[93,87,76],'cruce':[100,90,73]}
def zonas(esc):
 l=[]
 for d in esc['nuevos']:
  k=d['k'];tone=np.array(COLORES[BARRIO[k]['tema']],float)
  if 'tipo'in d:
   etiqueta=d['ref'];est=int(k[1:]);margen=RETIRO[d['via']]
   vr=np.array(d['acceso']);lo=sh.LineString(vr)
   # Entrar desde el arcén, sin cubrir la traza de rodadura.
   inicio=min(margen-.5,lo.length*.46)
   geo=sh.LineString([lo.interpolate(r).coords[0]for r in np.linspace(inicio,lo.length,17)])
   w=.51+.043*((est+ord(etiqueta[-1]))%5)
   if etiqueta in ('L0273-A','L1085-A'):w=.76
   l.append((etiqueta+'i',geo,w,.92,tone))
   g=casa(d).buffer(-.66)
   l.append((etiqueta+'s',g,.37,.98,tone+[-3.,-4.,-4.]))
   # Unión de cada puerta con el zócalo, también delante de las entradas secundarias.
   for i,pt in enumerate(MED[d['tipo']]['peldaños']):
    if pt[2]>.01:continue
    a=alzado(d,pt[:2]);p=sh.Point(a)
    if i==0:dest=vr[-1]
    else:dest=a+unidad(a-origen(d))*1.41
    inicio=a+unidad(origen(d)-a)*1.44
    l.append((etiqueta+'e'+str(i),sh.LineString([inicio,a,dest]),.86,.94,tone+[4.,4.,3.]))
  elif d['uso'].startswith('misc_'):
   v=exterior(d)
   if 'woodblock' in d['uso']:v=v.buffer(.26)
   w=.61 if d['uso']=='misc_barrelempty'else .37
   l.append((d['ref']+'j',v,w,.87,tone+[-3.,-4.,-5.]))
 return l
def ejecutar(caja,suelo):
 esc=read(T/caja/'obra.json')
 lista=zonas(esc)
 so.PAR=teselas(lista,so.sk.ancho)
 so.BASE=BASE;so.PARENT=MP;so.Z=T;so.previo=lambda:(None,H);so.zonas=lambda:lista
 print('Pares',len(so.PAR),'marcas',len(lista),flush=True)
 # El pintor oficial usa la diagonal de Baltic y no altera los bloques ajenos.
 so.preparar(T/suelo)
 m=read(T/suelo/'capas.json');ns=m['capas']
 assert m['antes']==MP and all(n.startswith('data/layers/')for n in ns)
 vistos={k for n,p in ns.items()for k in p['interior']}
 faltan=set(t for t,*_ in lista)-vistos
 casas=set(d['ref']for d in esc['nuevos']if 'tipo'in d)
 print('Patios',len(casas),'cambios',sum(f['pixeles']for f in ns.values()),'cubiertos',len(vistos),'sin marca',len(faltan),sorted(faltan)[:13])
 print('Sin piso o acceso',sorted([(k,q)for k in casas for q in 'is'if k+q not in vistos]),flush=True)
 assert not any(k+q not in vistos for k in casas for q in 'is')
 assert not any(v['exterior'] for v in ns.values())
if __name__=='__main__':ejecutar(*sys.argv[1:])
