"""Edición de Once conservando íntegros los archivos de Localidades, el terreno y la navegación."""
from paquete_o import *
from edicion_k import EDIT,huella,comprobar_edicion,zipadd,final as cerrar,Flujo
def identidad():
 p=ANT/EDIT
 assert EDIT==M['archivo_edicion']and p.stat().st_size==M['edicion_bytes']and huella(p)==M['edicion']
 with zipfile.ZipFile(p)as z:
  index=json.loads(z.read('sha256.json'));doc=z.read('fuente.json');h=json.loads(doc)
  assert len(index)==7848 and list(index)+['sha256.json']==z.namelist()
  assert code(doc)==index['fuente.json']and h['entrega']==MP and h['terreno_final']==WP
  assert h['registro_actual']=='nucleos/Baltic-Hitos.json'
  assert index[h['wrp_actual']]==WP and index[h['config_actual']]==M['plantillas']and index['nucleos/config/config.bin']==M['config']
  return p,h,index,doc
def preparar(caja,nativo,prueba=False):
 r=lote(caja);sect=area(nativo)
 m=read(r/MAN);wr=read(sect/'wrp.json')
 pub=read(r/'Baltic-Hitos.json')
 assert m['zip_releido']and m['padre']==MP and m['malla_sin_regenerar'] and m['mundo']==pub['mundo']==wr['wrp']and m['mapa']==pub['mapa']
 assert len(pub['integrados'])==23 and m['malla']==M['malla']
 p,h,hist,doc=identidad()
 nuevo={}
 def anotar(n,u,pin=None):
  assert n not in nuevo and '..'not in n and not n.startswith('/') and ':'not in n
  v=code(u)if isinstance(u,bytes)else huella(u)
  assert not pin or pin==v,(n,pin,v)
  nuevo[n]=u,v
 def an(x,u,pin=None):anotar('once/'+x,u,pin)
 for name in ['Baltic-Hitos.json',*m['indices']]:an(name,r/name,m['indices'].get(name))
 for name in ['wrp.json','registro.json','ajustes.json','seleccion.json','once.json']:an('sector/'+name,sect/name)
 an('sector/capas.json',r/'capas.json',m['hierba']['capas'])
 an('sector/pisos.json',r/'pisos.json',m['hierba']['pisos'])
 an('mundo/'+WRP,sect/'final'/WRP,wr['wrp'])
 an('config/config.cpp',CFG/'config.cpp',m['plantillas'])
 an('config/config.bin',CFG/'config.bin',m['config'])
 for n in ('EDICION.md','PLAN.md','Encargo-Astra.md','Revision-Astra.md'):an(n,REV/n)
 for n in ('parcelas.json','requisitos.json'):an('datos/'+n,E/n)
 for f in ('base','requisitos','modelos','correspondencia','encaje','croquis','sector','fusion','paquete','edicion','vistas','suelo','superficie'):
  nombre=f+'_o.py';an('fuentes/'+nombre,F/nombre)
 an('fuentes/interiores.json',F/'interiores.json')
 for radio in ('r2','r4'):
  bloque=sect.parent/radio
  an('controles/'+radio+'/seleccion.json',bloque/'seleccion.json')
  for modo in ('testigo','intervencion'):
   ruta=bloque/modo
   for n in ('entrada.json','sector.json','recibo.json',WRP,'nativo/output/'+WRP):
    an('controles/'+radio+'/'+modo+'/'+n,ruta/n)
 total=0
 for k in REFS:
  d=dato(k);pre=pref(k);root=carpeta(k)
  assert d==read(r/'modelos'/(k+'.json')) and m['archivos'][pre+'.pbo']==d['pbo']
  n=modelo(k)
  anotar('mlod/'+n,root/'Fuente'/n,d['archivos']['Fuente/'+n])
  for f,hx in d['compilados'].items():
   assert (f==pre+'.p3d')==f.endswith('.p3d')
   sub='odol/' if f.endswith('.p3d')else'material/'
   anotar(sub+pre+'/'+f,root/'project'/pre/f,hx)
   total+=1
  an('datos/'+k+'.json',root/'verificado.json')
  an('datos/'+k+'-pasos.json',root/'encaje.json')
  an('datos/'+k+'-caras.json',root/'caras.json')
  an('datos/'+k+'-planta.json',root/'paso.json')
  for f in ['Cotas.json','Solar.json','Encargo.md','Solar.obj','Solar.mtl','Uniones/'+k+'.obj']:
   an('plantillas/'+k+'/'+f,hoja(k)/f)
  with zipfile.ZipFile(entrega(k))as autor:
   for f,pin in d['archivos'].items():
    if f.startswith(('@','Referencias/','Capturas/')):continue
    an('autor/'+k+'/'+f,autor.read(f),pin)
 directorio=h['suelo_actual']
 assert directorio=='suelo/'+WORLD+'/'and not hist.keys()&nuevo.keys()
 respaldo='control/'+MP[:8]+'/'
 anteriores={}
 for n,par in read(r/'capas.json')['capas'].items():
  aq=directorio+n
  assert n.startswith('data/layers/') and hist[aq]==par['antes'] and not par['exterior']
  anotar(aq,T/m['hierba']['fase']/'capas'/n,par['despues'])
  anteriores[aq]=par['antes']
 assert len(anteriores)==m['hierba']['archivos']
 anotar(respaldo+'fuente.json',doc,hist['fuente.json'])
 meta=dict(h,padre=MP,mundo_padre=WP,actualiza=MP,edicion_que_sustituye=ED,entrega=m['mapa'],terreno_final=m['mundo'],edicion_anterior=ED,registro_actual='once/Baltic-Hitos.json',proximo='once/Baltic-Hitos.json',wrp_actual='once/mundo/'+WRP,config_actual='once/config/config.cpp',config_bin_actual='once/config/config.bin',auditoria_sector='once/sector/wrp.json',seleccion='once/sector/seleccion.json',colocaciones='once/'+ADJ,once='once/sector/once.json',capas_actuales='once/sector/capas.json',pisos='once/sector/pisos.json',nota='Leer once/EDICION.md. Once piezas colocadas. Se despeja la vegetación bajo las plantas bajas y los pasos. Las alturas y vías son las de Localidades. La malla de IA sigue aplazada hasta el final.')
 anotar('fuente.json',(json.dumps(meta,ensure_ascii=False,indent=2,allow_nan=False)+'\n').encode())
 idx={(respaldo+n if n in anteriores else n):v for n,v in hist.items()if n!='fuente.json'}|{name:pair[1] for name,pair in nuevo.items()}
 assert all(idx[respaldo+n]==pin for n,pin in anteriores.items())
 assert len(idx)==len(hist)+len(nuevo)-1==len({n.casefold() for n in idx})
 for x in ('registro_actual','proximo','config_actual','wrp_actual','recorridos','auditoria_sector','seleccion','colocaciones','capas_actuales'):assert meta[x]in idx
 assert not any(n.lower().startswith(('mlod/dz/','odol/dz/','once/dz/'))for n in nuevo)
 assert idx[meta['config_actual']]==m['plantillas']and idx[meta['config_bin_actual']]==m['config']
 mapa=read(r/'contenido.json')
 odol={k[5:]for k in idx if k.startswith('odol/')}
 mlod={k[5:]for k in idx if k.startswith('mlod/')}
 assert odol==mlod and len(odol)==M['edicion_modelos']+len(REFS)
 assert all(o['path']in odol or o['path'].startswith('dz/')for o in read(r/ADJ))
 pares={k.split('/',1)[1].lower():v for k,v in idx.items()if k.startswith(('odol/',directorio,'material/'))and not k.startswith('material/fuentes/')}
 assert len(pares)==M['edicion_contrastes']+total
 pares[WORLD+'/'+WRP]=idx[meta['wrp_actual']]
 pares[WORLD+'/config.bin']=idx[meta['config_bin_actual']]
 pares[WORLD+'/'+q.NM]=M['malla']
 for n,v in pares.items():assert mapa[n]==v,n
 rec=dict(modelos=len(odol),recursos=len(idx),contrastados=len(pares)-3,mundo_y_config_y_malla=3,componentes=len(mapa),hitos=sha(r/'Baltic-Hitos.json'))
 print('Contraste',rec,flush=True)
 if prueba:return
 out=r/EDIT
 if not out.exists():
  with p.open('rb',buffering=8*1024**2)as base,zipfile.ZipFile(base)as old,out.open('xb',buffering=8*1024**2)as dst,zipfile.ZipFile(Flujo(dst),'w',allowZip64=True)as z:
   ahora={}
   for j,(k,pin) in enumerate(hist.items()):
    if k=='fuente.json':continue
    n=respaldo+k if k in nuevo else k
    assert pin==idx[n]
    zipadd(z,ahora,n,old.read(k),pin)
    if j%1024==0:print('Edición',j,flush=True)
   for n,(b,pin) in nuevo.items():zipadd(z,ahora,n,b,pin)
   assert ahora==idx
   cerrar(z,ahora)
 assert comprobar_edicion(out)==idx
 with zipfile.ZipFile(out)as z:
  h=json.loads(z.read('fuente.json'))
  assert h==meta and json.loads(z.read(h['registro_actual']))==pub
 rec.update(mapa=m['mapa'],mundo=m['mundo'],anterior=M['edicion'],fichero=EDIT,sha=huella(out),bytes=out.stat().st_size)
 guardar(r/'edicion.json',rec)
 print('Edición leída',rec['sha'],rec['bytes'])
if __name__=='__main__':preparar(sys.argv[1],sys.argv[2],len(sys.argv)>3)
