from territorio import *
def grupo(caja,hoja):
 sys.path.insert(0,str(TALLER/hoja))
 import enlace as en
 f,v,pin,script,c,rel=en.job('views')
 q=read(TALLER/caja/'Baltic-Poblacion.json')
 assert v['graph']['package']==q['mapa']and v['graph']['wrp']==q['mundo']
 info=read(en.P/rel/'installed.json')
 assert info['addons']==q['archivos']and info['job']==pin
 return en,v,rel
def obtener(caja,hoja):
 en,v,rel=grupo(caja,hoja)
 ids=set(q['id']for q in v['mission']['views'])
 base=en.P/rel
 data=en.ps("$d=Join-Path $base '"+rel+"'\n"+r"""$p=Join-Path $d 'events.jsonl'
if(Test-Path -LiteralPath $p){$rows=@(Get-Content -LiteralPath $p -Encoding utf8|ForEach-Object {$_|ConvertFrom-Json});[pscustomobject]@{images=@($rows|Where-Object {$_.event -eq 'IMAGE'});terminal=@($rows|Where-Object {$_.event -eq 'DONE'});tail=@($rows|Select-Object -Last 2)}|ConvertTo-Json -Depth 4 -Compress}""")
 if not data:print('aún sin sucesos');return
 d=json.loads(data)
 print('imágenes',len(d['images']),'terminal',len(d['terminal']),'último',[(u.get('event'),u.get('site')) for u in d['tail']],flush=True)
 doc={}
 for e in d['images']:
  k=e['site'];n=e['source']
  assert re.fullmatch(r'capture_\d{8}_\d{6}_\d{3}\.jpg',n) and k in ids
  f=en.fetch(rel+'/images/'+n,e['sha'])
  with Image.open(f)as img:
   assert img.format=='JPEG'and img.width>850 and img.height>480
  if e['candidate']or k not in doc:doc[k]=dict(toma=str(f),sha=e['sha'],estable=e['candidate'])
 path=en.P/'lecturas.json'
 prev=read(path)if path.exists()else {}
 assert prev.keys()<=doc.keys()
 for k,r in doc.items():
  if prev.get(k)!=r:print(k,r['estable'],Path(r['toma']).name,flush=True)
 path.write_bytes(enc(doc))
if __name__=='__main__':obtener(*sys.argv[1:])
