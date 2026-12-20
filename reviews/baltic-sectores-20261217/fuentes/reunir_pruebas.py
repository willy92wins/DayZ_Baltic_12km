from comun import *
def compilar(root):
 p=read(root/'perfiles.json');a=read(root/'wrp.json')
 assert p['terreno']==a['wrp']
 regs=read(root/'arbolado.json')
 assert regs['total']==a['vegetacion']==2560580 and regs['traslados']==a['movidos']==7417 and regs['solo_cota']==a['solo_vertical']==77959
 assert sum(i['ajustes']for i in p['sectores'])==a['xyz']
 assert sum(i['relieve']for i in p['sectores'])==a['nodos']
 assert len(p['sectores'])==16
 ls=read(root/'lineas.json')
 s=read(root/'litoral.json')
 assert len(ls['caminos'])==p['sendas']==108
 assert len(ls['estaciones'])==14
 print('Vías',p['longitudes'],p['pendientes'],p['obras']['restricciones'],p['obras']['antes'][5],p['obras']['despues'][5],p['obras']['mejora_m'],flush=True)
 phy={f:read(D/f/'fisica.json')for f in ('saba10','cauces7','pinar')}
 fis={n:sum(u[n]for u in phy.values())for n in ('antes','actual','caras_antes','caras_despues','bytes_antes','bytes','warnings_iniciales','warnings')}
 fis.update({n:max(u[n]for u in phy.values())for n in ('maximo','sobre','bajo')})
 print('Física',fis,flush=True)
 assert fis['antes']==21161 and fis['actual']==4652 and fis['warnings']==0
 obras={f:read(D/f/'obra.json')for f in ('viales2','via2','cauces7','saba10','pinar')}
 viales=obras['viales2']['totales'];assert viales['rodadura']==363532 and viales['piezas']==1203
 assert all(j['coincidencia']for f in obras.values()for j in f['objetos'].values())
 assert len(set(k for q in obras.values()for k in q['objetos']))==1327
 print('Protecciones',a['suelo'],viales,flush=True)
 urb=read(root/'reparto5.json');lleg=read(root/'llegadas5.json')
 aprox=read(E/'llegadas.json')
 assert len(lleg)==len(aprox['puntos'])==14 and len(urb)==74
 pedidos=[u['propuesto']for u in aprox['puntos'].values()]
 def extremos(r):return [min(u[r]for u in pedidos),max(u[r]for u in pedidos)]
 llegadas={n:extremos(n)for n in ('metros','tronco','raiz','ramaje','invasion','maxima')}
 assert llegadas['invasion'][1]==0
 print('Accesos',llegadas,flush=True)
 peri=read(root/'rendimiento.json');assert peri['fuente']==a['wrp']
 assert peri['resumen']['hotspots']['vegetation_256m']['max']==1948
 resumen=dict(entrada=A['mapa'],mundo=a,relieve=p,orillas=s,regional=peri,componentes=phy,reduccion=fis,
  unidades={k:len(u['objetos'])for k,u in obras.items()},viales=viales,llegadas=llegadas,
  emplazamientos=Counter(x['tipo']for x in urb),distintas=sum(1+len(i['variantes'])for i in urb),estaciones=len(ls['estaciones']),
  canales={k:read(D/k/'control_cauces.json') for k in ('cauces7','pinar')},saba=read(D/'saba10/cambio.json'))
 print('Perfil',resumen['distintas'],resumen['unidades'],len(enc(resumen)),flush=True)
 save(E/('obra-'+root.name[0]+'.json'),resumen)
if __name__=='__main__':compilar(D/sys.argv[1])
