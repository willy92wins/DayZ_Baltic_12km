"""Construcción acumulada. Conservar íntegra la versión de autor de los elementos sustituidos."""
from inventario_r import *
def editar(root,pasos,lote,compar,piso):
 if not __debug__:raise RuntimeError('No desactivar los contrastes')
 m,mods=aportes(root,pasos,lote,compar,piso)
 ANT=pk.A;MAP=pk.ID0
 print('Edición de partida',ANT['edicion'][:10],len(mods),flush=True)
 a=pk.D0/ANT['archivo_edicion']
 assert huella(a)==ANT['edicion']
 p=root/EDIT;idx={}
 if not p.exists():
  with a.open('rb',buffering=8*1024**2)as base,zipfile.ZipFile(base) as prev,p.open('xb',buffering=8*1024**2)as dst,zipfile.ZipFile(Flujo(dst),'w',allowZip64=True)as z:
   def add(k,b,h=None):zipadd(z,idx,k,b,h)
   hist=json.loads(prev.read('sha256.json'));header=json.loads(prev.read('fuente.json'))
   assert list(hist)+['sha256.json']==prev.namelist()and header['entrega']==MAP and header['terreno_final']==ANT['mundo']
   assert header['registro_actual']=='kingisepp/Baltic-Hitos.json'and len(hist)==5749
   previo=read(pk.D0/'registro_kingisepp.json')
   previos={'suelo/'+WORLD+'/'+n:c['antes']for n,c in read(piso/'capas.json')['capas'].items()}
   for o in previo:
    if o['ref']in ADIC:
     previos['odol/'+o['path']]=o['sha']
     previos['mlod/'+o['path']]=read(pk.PLAZA/'pieza.json')['ficheros'][PIEZAS[o['ref']]]['mlod']
   previos['kingisepp/mundo/'+WRP]=m['terreno']['base']
   assert all(hist[k]==h for k,h in previos.items())and len(previos)==13
   assert not any(n.startswith('control/'+MAP[:8]+'/')for n in hist)
   assert all(n in previos or n.startswith('kingisepp/') for n in set(hist)&set(mods))
   for i,(n,b)in enumerate(hist.items()):
    pref='control/'+MAP[:8]+'/'if n=='fuente.json'or n in mods else ''
    add(pref+n,prev.read(n),b)
    if i%1000==0:print('Conservadas',i+1,flush=True)
   for n,(b,h) in mods.items():add(n,b,h)
   info=dict(header,padre=MAP,mundo_padre=ANT['mundo'],actualiza=MAP,edicion_que_sustituye=ANT['edicion'],entrega=m['mapa'],terreno_final=m['mundo'],edicion_anterior=ANT['edicion'],plaza_kingisepp='kingisepp/plaza/obra.json',recorridos='kingisepp/plaza/paseo.json',auditoria_sector='kingisepp/plaza/sector/equivalente.json',nota='Leer kingisepp/LEEME.md y kingisepp/Baltic-Hitos.json. Para la intervención actual ver kingisepp/plaza. El WRP de 8b6e3bb4 cambia en un byte del índice de la celda 36427. La malla de IA provisional se conserva.')
   add('fuente.json',enc(info));final(z,idx)
 print('Releyendo',p.stat().st_size,flush=True)
 check=comprobar_edicion(p)
 if idx:assert check==idx
 idx=check
 with zipfile.ZipFile(a)as prev,zipfile.ZipFile(p)as z:
  hist=json.loads(prev.read('sha256.json'));nueva=json.loads(z.read('fuente.json'))
  assert nueva['entrega']==m['mapa'] and nueva['terreno_final']==m['mundo'] and len(idx)==len(hist)+len(mods)+1
  for n,h in hist.items():assert idx[('control/'+MAP[:8]+'/' if n=='fuente.json'or n in mods else '')+n]==h
  for n,(file,h) in mods.items():
   assert idx[n]==huella(file)and (not h or h==idx[n]),n
 odol={k[5:]for k in idx if k.startswith('odol/')}
 mlod={k[5:]for k in idx if k.startswith('mlod/')}
 assert odol==mlod and len(odol)==1400 and {u['path']for u in read(root/'registro_kingisepp.json')if u['ref']in MODS}<=odol
 metas={k.split('/',1)[1]:v for k,v in idx.items()if k.startswith(('odol/','suelo/'+WORLD+'/','material/'))and not k.startswith('material/fuentes/')}
 assert len(metas)==ANT['edicion_contrastes']+1,len(metas)
 metas[WORLD+'/'+WRP]=idx['kingisepp/mundo/'+WRP]
 metas[WORLD+'/config.bin']=idx['kingisepp/config/config.bin']
 metas[WORLD+'/'+NM]=ANT['malla']
 path=root/m['fichero']
 assert huella(path)==m['mapa']
 control={}
 regs,tabla=pbo_control(path,root,pasos,lote,compar,piso,control)
 assert read(root/'contenido.json')==control
 assert regs==m['archivos']and tabla==m['pbo']
 for k,v in metas.items():assert control[k]==v,k
 recibo=dict(mapa=m['mapa'],mundo=m['mundo'],anterior=ANT['edicion'],fichero=EDIT,sha=huella(p),bytes=p.stat().st_size,modelos=len(odol),recursos=len(idx),contrastados=len(metas)-3,mundo_y_config_y_malla=3,componentes=len(control),hitos=sha(root/'Baltic-Hitos.json'))
 save(root/'edicion.json',recibo);print(recibo,flush=True)
def pbo_control(path,root,pasos,lote,compar,piso,control):
 from paquete_r import p
 return p.auditar(path,*delta(root,pasos,lote,compar,piso),pk.BD,control)
if __name__=='__main__':editar(*(pk.T/q for q in sys.argv[1:]))
