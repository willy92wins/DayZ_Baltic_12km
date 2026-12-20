from fuentes import *
from pathlib import Path
import shutil,ast,zipfile
C=Path(os.environ['BALTIC_C']);vault=C.parents[3];M=C.parents[1]
dst=Path(os.environ['PAS_DEST']);e=dst/'evidencia';source=dst/'fuentes'
work=P/'obra03';title='Baltic-Meandros';out=work/'previa'
ses='2026-12-14-baltic-meandros.md'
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
def archive():
 assert M.name=='DayZ_Baltic_12km' and vault.name=='AI'
 assert dst.parent==W/'reviews' and dst.name=='baltic-meandros-20261214'
 scripts='basezip fuentes geometria casos agrupar borde tallar revisar medidas recodos fondos perfiles hilo anterior extremos ultimo balance reponer mundo_cauces control_cauces paquete_cauces vistas cerrar'.split()
 for name in scripts:
  f=P/(name+'.py');ast.parse(f.read_text('utf-8'))
  copy(f,source/f.name)
 for n in ('atlas.html','lamina.cjs','comprobar.cjs','detalle.cjs'):copy(P/n,source/n)
 copy(P.parent/'A/local.cmd',source/'local.cmd.txt')
 for name in ('anclajes.json','cambios.npz','cauces.json','islas.json','hilo.json','cauce-LE.json','cauce-SA.json','prueba_atlas.json','web.log','invariantes.json','margen_final.json','modelos_leidos.json','resumen.json','uniones.json','solapes.json','extremos.json','comparativa6.json','perfiles.json','perfiles.log','anterior.log','ext.log','balance3.log','cauces.log','visor.log'):
  copy(P/name,e/name)
 for name in ('models.json','author.json','native.log'):copy(P/'cauces'/name,e/'cauces'/name)
 for item in read(P/'cauces/models.json'):
  n=Path(item['name']).name
  path=P/'cauces'/(str(item['oid'])+'.npy')
  copy(path,e/'cauces'/path.name)
  for a,b,key in [('mlod','project/tramos','source'),('odol','native/output','compiled')]:
   f=P/'cauces'/b/n;assert sha(f)==item[key]
   copy(f,dst/'modelos'/a/n)
 for n in ['hilo','inicio_atlas','seccion','bloqueos','perfil','fondos']+[s+str(j) for j in range(11)for s in ('suelo','bajo','perfil')]:
  copy(P/(n+'.png'),dst/'vistas'/(n+'.png'))
 for ext in ('.html','.png'):
  f=P/(title+ext);copy(f,dst/'vistas'/f.name);copy(f,O/f.name)
 copy(P/'PROCEDIMIENTO.md',dst/'PROCEDIMIENTO.md')
 print('archivadas fuentes, modelos y visor',dst)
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
def logs(path,models):
 import re
 terms=[Path(m['name']).stem.encode('ascii') for m in models]
 pat=re.compile(b'|'.join(terms))
 matched=[];total=0
 with path.open('rb') as f:
  for line in f:
   if b"Unknown object class 'pond'" in line:total+=1
   if pat.search(line):matched.append(line)
 body=b''.join(matched)
 assert all(k in body for k in terms)
 assert b'PerfWarning'not in body
 create(e/'mundo/modelos.log',body)
 notices=sum(1 for line in matched if b"Unknown object class 'pond'" in line)
 create(e/'mundo/clases.json',json.dumps(dict(pond_en_modelos=notices,pond_global=total),indent=2))
 print('Avisos pond',notices,total)
def close():
 test=read(P/'zip3.json');pk=out/(title+'.zip');origzip=O/m0['fichero']
 assert test['zip_releido'] and sha(pk)==test['zip'] and test['bytes']==pk.stat().st_size
 assert test['zip']!=m0['mapa'] and sha(origzip)==m0['mapa']
 reg=read(work/'relectura.json')
 assert reg['fallos_pose']==0 and reg['wrp']==sha(work/'certified.wrp')
 assert 'conexiones 19' in (P/'balance3.log').read_text('utf-8')
 proof=read(P/'prueba_atlas.json');assert len(proof['stats'])==11 and proof['wide']<=390 and not proof['errors']
 compare=read(P/'comparacion3.json');assert compare['actual']==reg['wrp'] and compare['anterior']==m0['mundo']
 pbo=read(P/'pbo3.json');worldpack=pbo['narva_trial.pbo']
 assert pbo['baltic_stream_pilot.pbo']['padre']==pbo['baltic_stream_pilot.pbo']['ahora']
 assert worldpack['modelos']['baltic_trial.wrp']==reg['wrp']
 models=read(P/'cauces/models.json')
 assert len(models)==8
 for model in models:
  info,=[x for x in pbo.values()if model['name'].startswith(x['namespace']+'/')]
  k=model['name'][len(info['namespace'])+1:]
  assert info['modelos'][k]==model['compiled'] and info['antes'][k]==model['original']
  assert sha(P/'terreno'/model['name'])==model['compiled']
 assert reg['altura_sha']==read(P/'resumen.json')['relieve_sha'] and test['malla']==m0['malla']
 body=read(P/'resumen.json')
 body.update(perfiles_base=116,cortes_base=19,reparados_antes=19,reparados=19,revisados_ahora=4,margen_planimetrico_m=.00015,recorte=read(P/'solapes.json'),piezas=models,comparativa6=read(P/'comparativa6.json'),hilo={k:v for k,v in read(P/'hilo.json').items()if k!='coordenadas'})
 manifest=dict(unidad=m0['unidad'],fecha='2026-12-14',estado='Variante privada de Suyda, Zhelcha, Lemovzha y Saba. Malla heredada. Solo verificación local.',fichero=pk.name,mapa=test['zip'],bytes=test['bytes'],archivos=test['archivos'],mundo=reg['wrp'],padre=m0['mapa'],malla=m0['malla'],malla_generada_con_mundo=m0['malla_generada_con_mundo'],malla_corresponde_a_este_mundo=False,probado_en_cliente=False,probado_en_servidor=False,zip_releido=True,resto_recursos_narva_iguales=True,contenido_retenido_sha=worldpack['resto'],controles=reg,medidas=body,agua=pbo['baltic_water_v30.pbo'],uniones=read(P/'uniones.json'),pbo=pbo,comparacion=compare)
 assert len(manifest['uniones'])==19 and all(r[t]['unida'] for r in manifest['uniones'].values() for t in ('contacto','visible'))
 copy(pk,O/pk.name,test['zip'])
 create(O/(title+'.json'),json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
 copy(O/(title+'.json'),e/(title+'.json'))
 for name in ('uniones.json','solapes.json','comparacion3.json','vegetacion3.npz','pbo3.json','zip3.json','control3.log','balance3.log','paquete3.log','wrp3.log'):copy(P/name,e/name)
 for name in ('inputs.json','autor.json','relectura.json','native/result.json'):copy(work/name,e/'mundo'/Path(name).name)
 logs(work/'native/native.log',models)
 short=test['zip'][:8];wr=reg['wrp'][:8]
 report=link(dst/'README.md');atlas=link(O/(title+'.html'));fig=link(O/(title+'.png'));download=link(O/pk.name)
 council=link(prev/'council/SCORECARD.md');desc=link(O/(title+'.json'))
 detail=link(dst/'vistas/hilo.png')
 menu=f"[ZIP privado]({download}) · [Visor 2D y 3D]({atlas}) · [Antes y después]({fig}) · [Informe]({report}) · [Manifiesto]({desc}) · [Council anterior]({council})"
 assets=f"[Prueba sobre los triángulos]({link(e/'hilo.json')}) · [Planta del Suyda]({detail}) · [Cotas y orillas]({link(e/'resumen.json')}) · [Relectura del mapa]({link(e/'comparacion3.json')}) · [Perfiles a escala vertical ×3]({link(dst/'vistas/fondos.png')}) · [Procedimiento]({link(dst/'PROCEDIMIENTO.md')})"
 msg=(P/'informe.md').read_text('utf-8').replace('@@MENU@@',menu.replace(f" · [Informe]({report})",'')).replace('@@TEST@@',assets).replace('@@MAP@@',test['zip']).replace('@@WRP@@',reg['wrp']).replace('@@CAMBIOS@@',str(compare['plantas_reajustadas'])).replace('@@SHORT@@',short)
 create(dst/'README.md',msg);create(O/(title+'.md'),msg)
 prefix=f'**Baltic {short} · Meandros, fondos y paso del Suyda · 14 de diciembre de 2026.**'
 status=f"""{prefix} {menu}

La variante privada se basa en Cruces 0a609acd. Mundo {wr}, 77 cotas y ocho modelos. Se han suavizado diez zonas de orilla y ocho fondos, sin ocupar el canal navegable, los humedales ni los apoyos. Los cuatro sectores releídos conservan los enlaces. Continúan 19 de 19 en geometría con los otros quince resultados heredados. El visor compara once encuadres con perfiles A–B. Las dos esquinas protegidas más visibles son la del canal al suroeste del Lemovzha y la punta interior de la isla del Zhelcha.

Sin despliegue, sin cliente y sin servidor. La malla 46b83c00 pertenece al mundo 6843f5e2. Regenerar solo con el terreno definitivo en el portátil. Avisar antes de abrir DayZ. No activar aprobación permanente. El arroyo del Suyda queda muy estrecho entre las piedras. No usarlo como prueba de paso de lancha. Revisar en el juego el contacto de la grava y los reflejos en las curvas, en especial las dos zonas protegidas y el paso bajo el tren.

"""
 session='# Baltic · Meandros y fondos\n\n'+status+assets+f"\n\nSe guardaron [modelos]({link(dst/'modelos')}) y [fuentes]({link(source)}). Árbol compartido con cambios anteriores, sin commit ni publicación. Sin uso del MCP de DayZ.\n"
 create(vault/'30_Sessions'/ses,session)
 anchor='**Baltic 0a609acd · Puente del Suyda y unión del Zhelcha · 14 de diciembre de 2026.**'
 for path in (W/'HANDOFF.md',W/'ACTIVE-WORK.md'):
  insert(path,anchor,status+'### Antecedente del puente y las dos uniones\n\n',prefix)
 ref=f"{prefix} [Sesión](../30_Sessions/{ses}) · [Informe]({report}) · [Visor]({atlas}). Diez zonas retocadas y ocho fondos. Diecinueve cortes unidos en geometría, cuatro revisados ahora. Malla heredada.\n\n"
 insert(M.parent/'_estado-proyectos.md',anchor,ref,prefix)
 print('entrega',test['zip'],reg['wrp'],test['bytes'])
if __name__=='__main__':
 if 'archive'in sys.argv:archive()
 else:close()
