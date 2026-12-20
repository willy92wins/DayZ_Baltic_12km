"""Edición acumulada de Baltic. Conservar el WRP de cada capa y separar los suelos históricos."""
from paquete16 import *
from edicion_k import EDIT,huella,comprobar_edicion,zipadd,final,Flujo
def identidad():
 p=ANT/EDIT
 assert EDIT==M['archivo_edicion']and p.stat().st_size==M['edicion_bytes']and huella(p)==M['edicion']
 with zipfile.ZipFile(p)as z:
  index=json.loads(z.read('sha256.json'));doc=z.read('fuente.json');h=json.loads(doc)
  assert len(index)==6885 and list(index)+['sha256.json']==z.namelist()
  assert code(doc)==index['fuente.json']and h['entrega']==MP and h['terreno_final']==WP
  assert h['registro_actual']=='cuatro/Baltic-Hitos.json'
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
 def an(x,u,pin=None):anotar('oficios16/'+x,u,pin)
 for name in ['Baltic-Hitos.json',*m['indices']]:an(name,r/name,m['indices'].get(name))
 for name in ['accesos.json','camaras.json']:an(name,sect/name)
 for name in ['wrp.json','registro.json','ajustes.json','seleccion.json']:an('sector/'+name,sect/name)
 an('mundo/'+WRP,sect/'final'/WRP,wr['wrp'])
 an('sector/capas.json',r/'capas.json',m['hierba']['capas'])
 an('EDICION.md',REV/'EDICION.md')
 an('Sakhal.md',REV/'Sakhal.md')
 for n in ('base','cine','variantes','casas'):an('datos/'+n+'.json',E/(n+'.json'))
 for f in sorted(DAT.iterdir()):
  if f.suffix in('.json','.npy'):an('datos/previos/'+f.name,f)
 for f in sorted(F.glob('*.py')):
  if f.stem not in ['banco16','galeria16','relatos16','limpiar16','entrega16','cierre16','album16','relevo16','retirar16','visita16']:an('fuentes/'+f.name,f)
 sel=read(sect/'seleccion.json')
 pz=T/sel['piezas']
 an('piezas.json',pz/'piezas.json',sel['lote'])
 origen=read(pz/'piezas.json')['ficheros']
 for ob in read(r/ADJ):
  key=ob['path']
  if ob['uso']=='ribera':assert key.startswith('dz/');continue
  assert ob['uso']=='entorno' and key.startswith(WORLD+'/hitos20/ent_')
  name=Path(key).stem
  anotar('mlod/'+key,pz/'project'/key,origen[name]['mlod'])
  anotar('odol/'+key,pz/'native/output'/(name+'.p3d'),origen[name]['odol'])
 for radio in ['sect03',nativo]:
  assert read(T/radio/'seleccion.json')==sel
  for modo in ['testigo','intervencion']:
   path=T/radio/modo
   for n in ['entrada.json','sector.json','recibo.json',WRP,'nativo/output/'+WRP]:
    an('controles/'+radio+'/'+modo+'/'+n,path/n)
 capas=read(r/'capas.json')['capas'];directorio='suelo/'+WORLD+'/'
 anteriores={}
 for n,k in capas.items():
  aq=directorio+n
  assert aq in hist and hist[aq]==k['antes']and not k['exterior']
  anotar(aq,T/m['hierba']['fase']/'capas'/n,k['despues'])
  anteriores[aq]=k['antes']
 assert hist.keys()&nuevo.keys()==anteriores.keys()
 respaldo='control/'+MP[:8]+'/'
 anotar(respaldo+'fuente.json',doc,hist['fuente.json'])
 meta=dict(h,padre=MP,mundo_padre=WP,actualiza=MP,edicion_que_sustituye=M['edicion'],entrega=m['mapa'],terreno_final=m['mundo'],edicion_anterior=M['edicion'],registro_actual='oficios16/Baltic-Hitos.json',proximo='oficios16/Baltic-Hitos.json',wrp_actual='oficios16/mundo/'+WRP,recorridos='oficios16/accesos.json',auditoria_sector='oficios16/sector/wrp.json',seleccion='oficios16/sector/seleccion.json',colocaciones='oficios16/'+ADJ,capas_actuales='oficios16/sector/capas.json',suelo_actual=directorio,nota='Leer oficios16/EDICION.md. Doce hitos, dieciséis oficios y sus accesos. Malla heredada. San Petersburgo y su metro se reservan para el final.')
 anotar('fuente.json',(json.dumps(meta,ensure_ascii=False,indent=2,allow_nan=False)+'\n').encode())
 idx={(respaldo+n if n in anteriores else n):v for n,v in hist.items()if n!='fuente.json'}|{name:pair[1] for name,pair in nuevo.items()}
 assert len(idx)==len(hist)+len(nuevo)-1==len({n.casefold() for n in idx})
 for x in ('registro_actual','proximo','config_actual','wrp_actual','recorridos','auditoria_sector','seleccion','colocaciones','capas_actuales'):assert meta[x]in idx
 mapa=read(r/'contenido.json')
 odol={k[5:]for k in idx if k.startswith('odol/')}
 mlod={k[5:]for k in idx if k.startswith('mlod/')}
 assert odol==mlod and len(odol)==M['edicion_modelos']+16
 assert all(o['path']in odol or o['path'].startswith('dz/')for o in read(r/ADJ))
 pares={k.split('/',1)[1].lower():v for k,v in idx.items()if k.startswith(('odol/',directorio,'material/'))and not k.startswith('material/fuentes/')}
 assert len(pares)==M['edicion_contrastes']+16
 pares[WORLD+'/'+WRP]=idx[meta['wrp_actual']]
 pares[WORLD+'/config.bin']=idx['cuatro/config/config.bin']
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
