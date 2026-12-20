"""Edición acumulada de las dos casas. Las rutas oficiales se resuelven desde la instalación local."""
from paquete_s import *
from edicion_k import EDIT,huella,comprobar_edicion,zipadd,final,Flujo
def identidad():
 p=ANT/EDIT
 assert EDIT==M['archivo_edicion']and p.stat().st_size==M['edicion_bytes']and huella(p)==M['edicion']
 with zipfile.ZipFile(p)as z:
  index=json.loads(z.read('sha256.json'));doc=z.read('fuente.json');h=json.loads(doc)
  assert len(index)==7088 and list(index)+['sha256.json']==z.namelist()
  assert code(doc)==index['fuente.json']and h['entrega']==MP and h['terreno_final']==WP
  assert h['registro_actual']=='oficios16/Baltic-Hitos.json'
  assert index[h['wrp_actual']]==WP and index[h['config_actual']]==M['plantillas']and index['cuatro/config/config.bin']==M['config']
  return p,h,index,doc
def preparar(caja,nativo,prueba=False):
 r=T/caja;sect=T/nativo
 m=read(r/MAN);wr=read(sect/'wrp.json')
 pub=read(r/'Baltic-Hitos.json')
 assert m['zip_releido']and m['padre']==MP and m['malla_sin_regenerar'] and m['mundo']==pub['mundo']==wr['wrp']and m['mapa']==pub['mapa']
 assert len(pub['integrados'])==12 and m['malla']==M['malla']
 p,h,hist,doc=identidad()
 nuevo={}
 def anotar(n,u,pin=None):
  assert n not in nuevo and '..'not in n and not n.startswith('/') and ':'not in n
  v=code(u)if isinstance(u,bytes)else huella(u)
  assert not pin or pin==v,(n,pin,v)
  nuevo[n]=u,v
 def an(x,u,pin=None):anotar('casas/'+x,u,pin)
 for name in ['Baltic-Hitos.json',*m['indices']]:an(name,r/name,m['indices'].get(name))
 for name in ['accesos.json','camaras.json']:an(name,sect/name)
 for name in ['wrp.json','registro.json','seleccion.json']:an('sector/'+name,sect/name)
 an('mundo/'+WRP,sect/'final'/WRP,wr['wrp'])
 an('config/config.cpp',CFG/'config.cpp',m['plantillas'])
 an('config/config.bin',CFG/'config.bin',m['config'])
 an('EDICION.md',REV/'EDICION.md')
 for n in ('partida','dependencia'):an('datos/'+n+'.json',E/(n+'.json'))
 for f in ('casas_s','partida_s','dependencia_s','vivienda_s','trazar_s','sector_s','fusion_s','paquete_s','acceso_s','vistas_s','edicion_s'):
  an('fuentes/'+f+'.py',F/(f+'.py'))
 for modo in ['testigo','intervencion']:
  path=sect/modo
  for n in ['entrada.json','sector.json','recibo.json',WRP,'nativo/output/'+WRP]:
   an('controles/'+modo+'/'+n,path/n)
 directorio='suelo/'+WORLD+'/'
 anteriores={}
 assert not hist.keys()&nuevo.keys()
 respaldo='control/'+MP[:8]+'/'
 anotar(respaldo+'fuente.json',doc,hist['fuente.json'])
 meta=dict(h,padre=MP,mundo_padre=WP,actualiza=MP,edicion_que_sustituye=M['edicion'],entrega=m['mapa'],terreno_final=m['mundo'],edicion_anterior=M['edicion'],registro_actual='casas/Baltic-Hitos.json',proximo='casas/Baltic-Hitos.json',wrp_actual='casas/mundo/'+WRP,config_actual='casas/config/config.cpp',config_bin_actual='casas/config/config.bin',recorridos='casas/accesos.json',auditoria_sector='casas/sector/wrp.json',seleccion='casas/sector/seleccion.json',colocaciones='casas/'+ADJ,nota='Leer casas/EDICION.md. Dos viviendas por referencia oficial. Los oficios y las superficies anteriores se conservan. Malla heredada. San Petersburgo y su metro se reservan para el final.')
 anotar('fuente.json',(json.dumps(meta,ensure_ascii=False,indent=2,allow_nan=False)+'\n').encode())
 idx={(respaldo+n if n in anteriores else n):v for n,v in hist.items()if n!='fuente.json'}|{name:pair[1] for name,pair in nuevo.items()}
 assert len(idx)==len(hist)+len(nuevo)-1==len({n.casefold() for n in idx})
 for x in ('registro_actual','proximo','config_actual','wrp_actual','recorridos','auditoria_sector','seleccion','colocaciones','capas_actuales'):assert meta[x]in idx
 assert not any(n.lower().startswith(('mlod/dz/','odol/dz/','casas/dz/'))for n in nuevo)
 assert idx[meta['config_actual']]==m['plantillas']and idx[meta['config_bin_actual']]==m['config']
 mapa=read(r/'contenido.json')
 odol={k[5:]for k in idx if k.startswith('odol/')}
 mlod={k[5:]for k in idx if k.startswith('mlod/')}
 assert odol==mlod and len(odol)==M['edicion_modelos']
 assert all(o['path']in odol or o['path'].startswith('dz/')for o in read(r/ADJ))
 pares={k.split('/',1)[1].lower():v for k,v in idx.items()if k.startswith(('odol/',directorio,'material/'))and not k.startswith('material/fuentes/')}
 assert len(pares)==M['edicion_contrastes']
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
   final(z,ahora)
 assert comprobar_edicion(out)==idx
 with zipfile.ZipFile(out)as z:
  h=json.loads(z.read('fuente.json'))
  assert h==meta and json.loads(z.read(h['registro_actual']))==pub
 rec.update(mapa=m['mapa'],mundo=m['mundo'],anterior=M['edicion'],fichero=EDIT,sha=huella(out),bytes=out.stat().st_size)
 save(r/'edicion.json',rec)
 print('Edición leída',rec['sha'],rec['bytes'])
if __name__=='__main__':preparar(sys.argv[1],sys.argv[2],len(sys.argv)>3)
