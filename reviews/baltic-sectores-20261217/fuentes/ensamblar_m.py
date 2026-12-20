from ensamblar_g import *
src=D/'L1';root=D/'M1';pinar=D/'pinar'
def preparar():
 prev=read(src/(pack+'.json'));obra=read(pinar/'obra.json');t=read(root/'wrp.json')
 assert prev['mapa']=='1f17ea1123b9be94fea0c28609686a303dce75ddd16b78729e11f15e29d9d092'
 assert t['wrp']==sha(root/'baltic_trial.wrp')=='91e78baccacad6eda3ef2207ff9b985f7c1f1eea44f06c9ae5af1b734664ddf1'
 assert (D/'traspaso-pinar.sha256').is_file()
 ctl=read(pinar/'control_cauces.json');anterior=read(D/'linde/control_cauces.json')
 assert all(ctl[k]==anterior[k]for k in ('visible','contacto','rocas','muestras_material','juntas'))
 assert read(pinar/'pinar.json')['nativo']['resguardo_canto_m']>.009 and read(pinar/'fisica.json')['warnings']==0
 assert len(obra['objetos'])==8 and all(m['coincidencia']for m in obra['objetos'].values())
 assert sha(pinar/'altura_prueba.npy')==sha(root/'altura_prueba.npy')and sha(pinar/'wrp.json')==sha(root/'wrp.json')
 a=read(src/'acabado.json')
 a.update(pliussa='pinar',prueba='M',base=prev['mapa'])
 save(root/'acabado.json',a)
 for n in ('ribera.json','reubicadas_validas.json','litoral.json','densidad.npz','llegadas5.json','ajuste_arcen.json','asientos.json','raices.json','lineas.json','reparto5.json','copas.json','carta.jpg','carta.webp'):enlazar(src/n,root/n)
 ctl=read(root/'control_terreno.json');informe=read(src/'rendimiento.json')
 assert len(ctl['objetos'])==4 and ctl['padre']==informe['fuente']and ctl['wrp']==t['wrp']
 informe.update(fuente=t['wrp'],cola_verificada=ctl['cola'],delta_final='Entre L y M sólo cambian cuatro valores Y en la tabla de objetos. Conservados todos los XZ, modelos y cantidades.')
 save(root/'rendimiento.json',informe)
 assert read(root/'perfiles.json')['terreno']==t['wrp']
 put(root/'plano/08-Entorno.csv',(src/'plano/08-Entorno.csv').read_bytes())
 print('Listo M',t['wrp'],a,flush=True)
def delta():
 k=read(src/(pack+'.json'));l=read(root/(pack+'.json'))
 assert k['mundo']!=l['mundo']and k['malla']==l['malla']
 def tabla(a):return {p['namespace']+'/'+n:h for p in a['pbo'].values()for n,h in p['recursos'].items()}
 t,u=tabla(k),tabla(l)
 assert t.keys()==u.keys()
 dif={n:[t[n],h]for n,h in u.items()if t[n]!=h}
 obra=read(pinar/'obra.json')['objetos']
 nombres={v['ruta']for v in obra.values()}|{n for n in t if n.endswith('baltic_trial.wrp')}
 assert 1<len(dif)<=len(nombres)==9 and set(dif)<=nombres
 print('Cambios de L a M',len(dif),l['mapa'],flush=True)
 save(E/'cambioLM.json',dict(antes=k['mapa'],ahora=l['mapa'],wrp=l['mundo'],diferencias=dif))
def puntos():
 from contacto import suelo,Plano
 t=np.load(root/'altura_prueba.npy')
 with np.load(pinar/'Pliussa-lectura.npz')as plano:
  g=Plano(plano['gravaV']);v=Plano(plano['vista'])
 for suf in ('','-sitios'):
  rows=read(D/('rutaL1'+suf+'.json'))
  d={j['id']:j for j in rows}
  pares=[d[k]for k in ('V28','V29')]
  if not suf:
   for row in pares:
    loc=[row['feet']]+row['alts'];u=np.array(loc)[:,::2]
    h=suelo(u,t);old=np.array(loc)[:,1];a=g.top(u);b=v.top(u)
    ok=(h>2.56)&(h>a+.04)&(h>b+.27)
    print(row['id'],np.c_[u,old,h,h-a,ok].round(3),flush=True)
    assert ok[0] and sum(ok)>1
    for j,k in enumerate(loc):k[1]=round(float(h[j]),6)
    row['alts']=[r for r,use in zip(loc[1:],ok[1:])if use]
    while len(row['alts'])<3:
     uv=u[0]*.78+u[len(row['alts'])]*.22
     z=suelo(uv[None,:],t)[0]
     assert z>max(g.top(uv[None,:])[0]+.04,v.top(uv[None,:])[0]+.27,2.56)
     row['alts'].append([float(uv[0]),round(float(z),6),float(uv[1])])
  save(D/('rutaM1'+suf+'.json'),pares)
def kit():
 from visor_fluido import construir
 construir('M1','visitaM','rutaM1.json')
if __name__=='__main__':
 {'preparar':preparar,'comparar':delta,'visita':kit,'puntos':puntos}[sys.argv[1]]()
