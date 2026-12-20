from pathlib import Path
import time,os,json,sys,re
P=Path(os.environ['PAS_HOME'])
v=P/sys.argv[1]
sys.path.insert(0,str(v))
import enlace as e
q=e.read(v/'geo-views.json');pin=q['pin'][:12];prefix='short-views-'+pin
folder=v/prefix
book=folder/'directo.json'
def sync():
 ps="$dir=Join-Path $base '"+prefix+"';$p=Join-Path $dir 'events.jsonl';"+r"""$ev=@(Get-Content -LiteralPath $p -Encoding utf8|ForEach-Object{$_|ConvertFrom-Json}|Where-Object {$_.event -notin @('MONITOR','VISTA')});[pscustomobject]@{clock=[datetime]::UtcNow.ToString('o');events=$ev}|ConvertTo-Json -Compress -Depth 6"""
 data=json.loads(e.ps(ps));ev=data['events']
 frames=[r for r in ev if r['event']=='IMAGE'and r['candidate']]
 for r in frames:
  assert re.fullmatch(r'capture_\d{8}_\d{6}_\d{3}\.jpg',r['source'])
  src=prefix+'/images/'+r['source']
  if not (v/src).is_file():
   tmp=e.fetch(src,r['sha']);print('OK',r['site'],tmp.name,flush=True)
 f=folder/'directo.tmp'
 f.write_text(json.dumps(data),encoding='utf8')
 os.replace(f,book)
 return ev[-1]['event'],len(frames)
limit=time.monotonic()+max(30,int(sys.argv[2]))
last=None
while time.monotonic()<limit:
 try:
  status=sync()
  if status!=last:print(status,flush=True);last=status
  if status[0]in ('DISPLAY_OFF','DONE','FAILED','CLEAN','PREFLIGHT_ERROR','RELEASE','NO_LAUNCH','RUN_ERROR','RETIRED'):break
 except Exception as err:
  print(type(err).__name__,str(err)[-110:],flush=True)
 time.sleep(20 if (last or [''])[0]=='QUEUE'else 12)

