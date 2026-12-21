"""Cruce físico de GR01 separado de la lectura de GetThrottle. Se conserva el dictamen inicial."""
from rodadura_o import *
def medir_paso(log,i,base):
 # init.c:108-110,121-147 y 157-165. BalticDriveInput.c:31-44 cuenta aplicaciones tras SetThrottle.
 # scripts/3_Game/vehicles/car.c:187-191 distingue el valor actual y el siguiente.
 serie=[r for r in log if r[0]=='D'and int(r[1])==i]
 ini=float(base['origen'][0]);sg=1-2*i
 x=np.array([vector(r[3])[0]-ini for r in serie])*sg
 t=np.array([float(r[2])for r in serie])
 paso=(abs(x)<=7.5);n=int(paso.sum())
 tramo=[r for j,r in enumerate(serie)if paso[j]]
 r=base['datos'][i]
 llegada,=[float(fila[2])for fila in log if fila[:2]==['ARRIVED',str(i)]]
 assert r['caso']==i and n==r['muestras']and n>11 and np.all(np.diff(t)>0)
 assert (t[paso]>=20).all()and max(t[paso])<llegada and x[paso][0]<-7 and x[paso][-1]>7
 rpm=np.array([float(w[9])for w in tramo])
 llamadas=np.array([int(w[11])for w in tramo])
 pedal=np.array([float(w[12])for w in tramo])
 vel=np.asarray([vector(w[5])for w in tramo])
 v=np.linalg.norm(vel[:,::2],axis=1)
 orden=np.clip(.1+(5.-v)*.25,0,.5)
 rueda=all(w[17]=='4'and all(w[c]=='true'for c in [20,23,26,29])for w in tramo)
 motor=all(w[8]=='true'for w in tramo)and min(rpm)>0
 mandos=bool(np.all(np.diff(llamadas)>0)and min(orden)>0)
 avance=np.diff(x[paso])
 metros=float(np.sum(avance))
 integral=float(np.sum(.5*(vel[:-1,0]+vel[1:,0])*sg*np.diff(t[paso])))
 cinematica=bool(np.all(avance>0)and abs(integral-metros)<.2 and abs(np.median(v)*3.6-r['kmh'][1])<.001)
 completo=bool(r['contacto_continuo']and rueda and motor and mandos and cinematica and
   r['motivo']=='ARRIVED_AND_STOPPED'and r['dano']<=.01 and r['sin_contacto']==0 and min(r['huellas'])>=3 and
   r['metros_a_salida']>8.5 and abs(r['centro_y'])<.016 and r['vertical_abs']<=.46 and r['angulo_abs']<=4.5 and
   r['desviacion']<=.54 and r['maxima_pausa']<=.27 and np.linalg.norm(vector(serie[-1][5])[[0,2]])*3.6<.8)
 return dict(sentido=r['sentido'],cruce_y_parada=completo,ruedas=rueda,motor=bool(motor),rpm=[min(rpm),max(rpm)],
    aplicaciones=int(llamadas[-1]-llamadas[0]),contador_creciente=mandos,orden_calculada=[float(min(orden)),float(max(orden))],
    GetThrottle=[float(min(pedal)),float(max(pedal))],lectura_acelerador='con señal'if max(pedal)>.01 else'inconclusa',
    diferencia_metros=abs(integral-metros),velocidad_coherente=cinematica)
def evaluar(stage):
 u,v,pin,d=enlace(stage);f=u.P/d
 idx=read(f/'index.json')
 assert pin==idx['job'] and all(sha(f/k)==h for k,h in idx['files'].items())
 log,poses=registros(f,idx,v)
 destino=E/stage/'rodadura';a=read(destino/'paso.json')
 assert a['envio']==pin and a['run']==idx['run']and a['control']==PROBE[2]and a['cierre_limpio']
 assert len(a['datos'])==2 and all(sha(destino/k)==h for k,h in a['archivos'].items())
 # Las únicas diferencias admisibles con la misión contrastada en visita61 son los nombres de sus dos logs.
 identificador='baltic_paso_zf_'+v['graph_pin'][:12]
 assert re.fullmatch('baltic_paso_zf_[a-f0-9]{12}',identificador)
 assert v['mission']['log']==identificador+'.log'and v['mission']['placement']==identificador+'_placement.log'
 original=(destino/'init.c').read_bytes()
 assert a['archivos']['init.c']==v['mission']['files']['init.c']==code(original)
 assert original.count(identificador.encode())==3
 assert code(original.replace(identificador.encode(),b'baltic_paso_zf_792e7554a0e2'))=='1b61d33bcebb8c6b6b875f2f46bf8aeaccafc9581dd43d80248331b88f562438'
 assert a['archivos']['routes.csv']==v['mission']['files']['routes.csv']=='cd92ec7a94bcf9275461f49f46c77e3f1896726935087ab6888bdcfc3b9cf7b1'
 assert a['archivos'][v['mission']['log']]==idx['files'][v['mission']['log']]
 datos=[medir_paso(log,i,a)for i in [0,1]]
 b=dict(prueba=sha(destino/'paso.json'),casos=datos,cruce_fisico=all(k['cruce_y_parada']for k in datos),
  alcance='El avance se contrasta con la velocidad integrada, las ruedas, la salud, el motor, la parada y el contador de mandos. La orden de aceleración se calcula a partir de la velocidad y del código ejecutado. Se conserva aparte la lectura de GetThrottle, sin inferir su valor ni el motivo de una lectura nula.')
 guardar(destino/'contraste.json',b);print(json.dumps(b,ensure_ascii=False))
if __name__=='__main__':evaluar(sys.argv[1])
