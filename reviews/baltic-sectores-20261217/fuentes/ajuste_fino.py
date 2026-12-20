from auditar_litoral import *
def afinar():
 with np.load(C/'zonacosta.npz')as r:todo,zona,nivel,dc=r['sel'],r['zona'],r['agua'],r['dc']
 with np.load(C/'litoral.npz')as g:y=g['y']
 original=np.load(C/'hh.npy');out=original.copy();extra=np.zeros_like(h,dtype=bool);lista=[]
 # Ajuste en el lado de tierra y en las extensiones secas de islas, manteniendo las cotas de los humedales y los apoyos.
 for x,z,d,i,cota in [(10527,632,28,4,2.125),(4050,9210,23,1,.75),(1438,1730,22,3,float(np.float32(2.65))),(10757,10236,29,2,float(np.float32(1.425))),(1374,1815,20,3,float(np.float32(2.65)))]:
  r,c=celda(*np.array([x,z]));q=np.zeros_like(h,dtype=bool)
  s=np.s_[r-7:r+8,c-7:c+8]
  a,b=np.mgrid[r-7:r+8,c-7:c+8]
  distancia=np.hypot(a*6-(N-z),b*6-x)
  q[s]=distancia<d+9
  # Suelo real sin apoyo, sin cauce, sin vías y siempre en el mismo lado de la orilla.
  puede=(~rv)&~hum&~campo['navegable']&~campo['apoyos']&~campo['firme']&~campo['tren']&(vial>18)&(tren>18)&(h>1.035)&(abs(y-cota)<.003)&(abs(h-cota)<.55)
  activo=(zona==i)&q&(todo|puede)
  # En la franja colindante, sólo cabe compensar el signo de las pendientes. No se toca ningún bajo de navegación.
  mov,ratio=optimizar(cota,activo,dc)
  variacion=h+mov-original
  rastro=np.clip((d+4-distancia)/13.,0,1);rastro=rastro*rastro*(3-2*rastro)
  variante=np.clip(variacion[s],-np.where(todo[s],.21,.15),np.where(todo[s],.21,.15))
  val=activo[s]&(abs(variante*rastro)>.0005)
  out[s][val]+=variante[val]*rastro[val]
  extra[s]|=(out[s]!=original[s])
  lista.append(dict(centro=[x,z],nodos=int(val.sum()),relacion=ratio))
 assert not (extra&(hum|rv|campo['navegable']|campo['apoyos'])).any()
 assert np.all((out[extra]<nivel[extra])==(h[extra]<nivel[extra]))
 res=evaluar(out)
 print('extra',int(extra.sum()),'libres',int((extra&~todo).sum()),[(int(q['grados30']),int(q['grados45']),round(float(q['percentiles'][2]),1))for q in res['calidad']])
 for a in res['picos'][:10]:print(a['xy'],a['giro'].round(2),a['tramos'].round(2))
 np.save(C/'hi.npy',out)
 (D/'hi_control.json').write_bytes(enc(dict(**res,foco=lista)))
if __name__=='__main__':afinar()
