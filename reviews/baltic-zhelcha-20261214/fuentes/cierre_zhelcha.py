from fuentes import *
from pathlib import Path
import shutil,ast,zipfile
C=Path(os.environ['BALTIC_C']);vault=C.parents[3];M=C.parents[1]
dst=Path(os.environ['PAS_DEST']);e=dst/'evidencia';source=dst/'fuentes'
work=P;title='Baltic-Zhelcha';out=work/'previa'
ses='2026-12-14-baltic-zhelcha.md'
def copy(a,b,dig=None):
 if dig is None:dig=sha(a)
 b.parent.mkdir(exist_ok=True,parents=True)
 if not b.exists():
  with a.open('rb') as f,b.open('xb') as z:shutil.copyfileobj(f,z,4*1024**2)
 assert not b.is_symlink() and sha(b)==dig,b
def create(p,s):
 p.parent.mkdir(exist_ok=True,parents=True)
 q=s if isinstance(s,bytes) else s.encode('utf-8')
 if not p.exists():
  with p.open('xb')as f:f.write(q)
 assert p.read_bytes()==q,p
def link(p):return '<'+p.as_posix()+'>'
prev=Path(os.environ['PREV_C'])
def insert(file,anchor,body,prefix):
 data=file.read_bytes();mark=anchor.encode('utf8')
 assert data.count(mark)==1,file
 nl='\r\n' if data[:data.index(mark)].endswith(b'\r\n') else '\n'
 block=body.replace('\n',nl).encode('utf-8')
 if prefix.encode('utf8')in data:
  assert block+mark in data
  return
 new=data.replace(mark,block+mark,1)
 assert file.read_bytes()==data
 file.write_bytes(new)
 assert file.read_bytes()==new
def archive():
 assert M.name=='DayZ_Baltic_12km' and vault.name=='AI'
 assert dst.parent==W/'reviews' and dst.name=='baltic-zhelcha-20261214'
 scripts='basezip fuentes geometria casos estanque tramo aprender boca pieza transicion generar registro lector_zhelcha control_z paquete_z vistas perfiles cierre_zhelcha'.split()
 for name in scripts:
  f=P/(name+'.py');ast.parse(f.read_text('utf-8'))
  copy(f,source/f.name)
 for n in ('atlas.html','lamina.cjs','comprobar.cjs'):copy(P/n,source/n)
 template=(P.parent/'A/local.cmd').read_text('utf-8').replace(str(P.parent),'%~dp0..')
 create(source/'local.cmd.txt',template)
 for name in ('islas.json','extremos.json','cauce-LE.json','cauce-SA.json','control.log','compilar.log','wrp.log','paquete.log','perfiles.log','perfiles.json','prueba_atlas.json','web.log','visor.log','pbo.json','zip.json','perfil_final.json','uniones.json'):
  copy(P/name,e/name)
 for name in ('models.json','author.json','native.log','curvas.npz'):copy(P/'lamina'/name,e/'lamina'/name)
 for name in ('registro.json','relectura.json'):copy(P/'zona'/name,e/'zona'/name)
 item,=read(P/'lamina/models.json')
 n=Path(item['name']).name
 for a,b,key in [('mlod','project/tramos','source'),('odol','native/output','compiled')]:
  f=P/'lamina'/b/n;assert sha(f)==item[key]
  copy(f,dst/'modelos'/a/n)
 for n in ['inicio_atlas','zonas','isla','seccion']+[a+str(j) for a in ('suelo','bajo','previo','perfil')for j in range(4)]:
  copy(P/(n+'.png'),dst/'vistas'/(n+'.png'))
 for n in ['brief.md','MANIFEST.md','SCORECARD.md','STATUS.md','lanes/neon.md','lanes/opus.md','lanes/local.md']:
  copy(C/n,dst/'council'/n)
 print('archivo',dst)
def close():
 test=read(P/'zip.json');pk=out/(title+'.zip')
 assert sha(O/m0['fichero'])==m0['mapa'] and sha(pk)==test['zip'] and test['zip_releido']
 reg=read(P/'zona/relectura.json')
 assert sha(orig/'certified.wrp')==m0['mundo']==reg['origen']
 assert reg['wrp']==sha(P/'zona/certified.wrp') and reg['fallos_pose']==0
 assert reg['altura_sha']==m0['controles']['altura_sha']
 proof=read(P/'prueba_atlas.json');assert len(proof['stats'])==4 and proof['wide']<=390 and not proof['errors']
 assert all(x['webgl'] and x['err']==0 for x in proof['stats'])
 pbo=read(P/'pbo.json');worldpack=pbo['narva_trial.pbo']
 assert worldpack['antes']=={'baltic_trial.wrp':m0['mundo']} and worldpack['modelos']=={'baltic_trial.wrp':reg['wrp']}
 assert pbo['baltic_stream_pilot.pbo']['padre']==pbo['baltic_stream_pilot.pbo']['ahora']
 water=pbo['baltic_water_v30.pbo']
 models=read(P/'lamina/models.json');item,=models
 assert not water['antes'] and water['modelos']=={Path(item['name']).name:item['compiled']}
 assert (P/'control.log').read_text('utf-8').rstrip().endswith('OK')
 result=read(P/'perfil_final.json')
 assert result['paso']['ahora'] and all(result[k]['empalme_max_m']<.001 and result[k]['perdida_m2']==0 and result[k]['sobre_isla_m2']==0 for k in ('visible','contacto'))
 body=dict(relieve_sha=reg['altura_sha'],nodos=0,sectores=['Z1'],revisados_ahora=1,heredados=18,reparados=19,modelos=1,piezas=models,desembocadura=result)
 compare=dict(anterior=m0['mundo'],actual=reg['wrp'],nodos=0,conservados=reg['objetos'],cambios_horizontales=0,cambios_verticales_fuera_de_plantas=0,plantas_reajustadas=0,wrp_identico=False,viales_y_clases_identicos=True,registro=read(P/'zona/registro.json'))
 manifest=dict(unidad=m0['unidad'],fecha='2026-12-14',estado='Variante privada de la desembocadura del Zhelcha. Solo geometría local. Malla heredada.',fichero=pk.name,mapa=test['zip'],bytes=test['bytes'],archivos=test['archivos'],mundo=reg['wrp'],padre=m0['mapa'],malla=m0['malla'],malla_generada_con_mundo=m0['malla_generada_con_mundo'],malla_corresponde_a_este_mundo=False,probado_en_cliente=False,probado_en_servidor=False,zip_releido=True,resto_recursos_narva_iguales=True,contenido_retenido_sha=worldpack['resto'],controles=reg,medidas=body,agua=water,uniones=read(P/'uniones.json'),pbo=pbo,comparacion=compare)
 assert len(manifest['uniones'])==19 and all(r[t]['unida'] for r in manifest['uniones'].values() for t in ('contacto','visible'))
 copy(pk,O/pk.name,test['zip'])
 create(O/(title+'.json'),json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
 copy(O/(title+'.json'),e/(title+'.json'))
 for ext in ('.html','.png'):copy(P/(title+ext),O/(title+ext))
 print('entrega',test['zip'],test['bytes'])
 atlas=link(O/(title+'.html'));sheet=link(O/(title+'.png'));report=link(dst/'README.md');meta=link(O/(title+'.json'))
 council=link(dst/'council/SCORECARD.md');route=link(O/pk.name)
 menu=f"[ZIP privado]({route}) · [Antes y después]({sheet}) · [Visor 2D y 3D]({atlas}) · [Manifiesto]({meta}) · [Council]({council})"
 prefix=f"**Baltic {test['zip'][:8]} · Desembocadura del Zhelcha · 14 de diciembre de 2026.**"
 status=f"""{prefix} {menu} · [Informe]({report})

Se resolvió el salto al sur de la punta del Zhelcha en la geometría compilada. En X 1427, la caída de 58,7 cm se reparte en unos 1,76 m de arroyo a estanque. En los 4 cm de la junta anterior quedan 2,36 mm visibles y 1,46 mm de contacto. Misma planta de la pieza, sin secar el humedal. La nueva pendiente añade 1,59 m² de contacto en los márgenes. Se conservan el paso con 1,25 m descontados por orilla, la isla, la grava y todos los apoyos. Medido Z1, otros 18 enlaces heredados.

El ZIP parte de Bordes fc286394. El mundo {reg['wrp'][:8]} conserva las 2.584.973 matrices y cambia un selector de modelo, el del objeto 16817669. Hay 16.674 modelos. Leer con [lector_zhelcha.py]({link(source/'lector_zhelcha.py')}) y el manifiesto nuevo. Conservar el modelo individual y la nueva referencia al regenerar el mundo desde fuentes anteriores. Sigue vigente la limitación entre las piedras del Suyda.

Sin despliegue, servidor ni cliente. Malla heredada 46b83c00 de 6843f5e2. Regenerar al final en el portátil, con aviso antes de abrir DayZ y sin activar aprobación permanente. En la siguiente visita bastará comprobar visualmente la unión desde aguas abajo y de lado, además del contacto en el extremo de la pieza vanilla.

"""
 note=f"""# Baltic · Desembocadura del Zhelcha

{menu}

La superficie del arroyo baja ahora con una curva hasta el nivel del estanque. En el eje X 1427, la diferencia de 58,7 cm se distribuye a lo largo de unos 1,76 m. La superficie que usa el juego para el contacto sigue un perfil propio y termina a la misma altura.

![Secciones de la desembocadura antes y después]({sheet})

## Comparación en la junta

Las muestras originales se sitúan en X 1427, Z 1153,34 y 1153,38. La diferencia actual entre ellas corresponde a la pendiente. El arroyo y el estanque conservan sus cotas originales.

| Medida | Agua visible | Agua de contacto |
|---|---:|---:|
| Cota alta | 3,237 m | 3,012 m |
| Cota de salida | 2,650 m | 2,650 m |
| Diferencia en esos 4 cm, antes | 58,70 cm | 36,20 cm |
| Diferencia en esos 4 cm, ahora | 2,36 mm | 1,46 mm |
| Mayor diferencia entre muestras a 2 mm a cada lado de la diagonal | 0,35 mm | 0,17 mm |
| Perfiles sobre la diagonal | 374 | 258 |

## Cómo se protegió el entorno

- El modelo original del arroyo se utiliza en 322 lugares. Se conserva entero, con sus piedras y su posición. La geometría del estanque estaba compartida por cuatro objetos. Solo el 16817669 usa la pieza local nueva.
- La planta de la pieza sigue midiendo 216 m². Se perfiló la propia lámina inferior en la desembocadura. Al ganar altura la superficie moja algo más de margen. El contacto aumenta 1,59 m² y la superficie visible 2,60 m², de los que 2,34 m² están en la máscara del humedal. No se pierde superficie mojada.
- El terreno, la clasificación del humedal y los nodos de apoyo permanecen intactos. En planta, 0,19 m² de la ganancia visual coinciden con la esquina de una celda de apoyo de la isla. El agua nueva queda a más de 1,86 m del contorno real de la isla 30 y la superficie activa a más de 21 cm de la pieza de grava. El agua de contacto no alcanza esa celda.
- Se conserva la conexión común del Zhelcha al descontar 1,25 m por orilla, igual que en el paquete anterior. La prueba es geométrica. No acredita el paso de una lancha por todo el arroyo.
- La franja más clara en el lado derecho de la planta corresponde al cambio de profundidad sobre el lecho original. La vista baja y las secciones muestran el encuentro de las láminas. El visor omite el detalle de las piedras, texturas, vegetación y efectos del motor.

## Paquete y límites

Se releyeron los tres PBO del ZIP. En el de agua se añade un solo P3D y se mantienen las 5.312 entradas anteriores. El PBO de arroyos es idéntico. En el del mundo cambia solo el WRP. El catálogo incorpora un nombre y se modifica una referencia de modelo. Se compararon el resto del binario y las 2.584.973 matrices, incluidos los apoyos, las carreteras, el ferrocarril y la vegetación. La malla procede de otra versión y se ha aplazado.

El modelo se compiló con el compilador nativo. El registro del WRP se editó de forma localizada y se releyó con el catálogo ampliado. Se revisó el visor web en escritorio y a 390 px de ancho. Falta ver en el motor el material animado, el contacto y el comportamiento en la unión. No se desplegó el paquete ni se abrió DayZ.

## Trazabilidad

ZIP SHA-256 `{test['zip']}`. Mundo `{reg['wrp']}`. Volver al ZIP anterior `{m0['mapa']}` revierte el cambio completo sin mezclar paquetes.

[Medidas]({link(e/'perfil_final.json')}) · [Cambio de referencia]({link(e/'zona/registro.json')}) · [Lectura del WRP]({link(e/'zona/relectura.json')}) · [PBO]({link(e/'pbo.json')}) · [Fuentes]({link(source)}) · [Piezas]({link(dst/'modelos')})

La entrega depende de las fuentes archivadas de Bordes, Meandros, Cruces y Pasos. El lector de la nueva versión es lector_zhelcha.py y recibe la ruta del WRP extraído y el manifiesto JSON. Al reconstruir desde el mundo anterior se usa la referencia de 16817669 registrada en evidencia/zona/registro.json y se incorpora el P3D asociado. El modelo original de los otros tres usos se mantiene.

Para reproducir el cálculo en una carpeta aparte, copiar local.cmd.txt como A/local.cmd, las fuentes a P y los tres testigos extremos.json, cauce-LE.json y cauce-SA.json de evidencia a P. El orden es basezip, geometria, casos, registro, generar con destino lamina, control_z, paquete_z, vistas y perfiles. Con Node se ejecutan comprobar.cjs y lamina.cjs. El cierre registra la entrega en el proyecto y no es necesario para reproducir los modelos.
"""
 create(O/(title+'.md'),note)
 create(dst/'README.md',note)
 create(vault/'30_Sessions'/ses,'# Baltic · Desembocadura del Zhelcha\n\n'+status+f"Se archivaron [fuentes]({link(source)}) y [modelos]({link(dst/'modelos')}). Sin commit por el estado compartido del árbol. Sin sesión del MCP de DayZ.\n")
 anchor='**Baltic fc286394 · Orillas del Lemovzha y el Zhelcha · 14 de diciembre de 2026.**'
 for path in (W/'HANDOFF.md',W/'ACTIVE-WORK.md'):
  insert(path,anchor,status+'### Antecedente de las dos orillas\n\n',prefix)
 ref=f"{prefix} [Sesión](../30_Sessions/{ses}) · [Informe]({report}) · [Visor]({atlas}). Desnivel resuelto en geometría local. Registro 16817669 individualizado. Malla aplazada.\n\n"
 insert(M.parent/'_estado-proyectos.md',anchor,ref,prefix)
 print('registro completo')
if __name__=='__main__':
 archive();close()
