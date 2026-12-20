from construir import *
def reconstruir():
 root=A/'relieve03';out=root/'native';P=A/'proyecto03';model=root/'baltic_trial.wrp'
 meta=read(root/'inputs.json')
 assert meta['source']==sha(model)==read(root/'autor.json')['modelo']
 assert sha('definitivo.npy')==read(root/'autor.json')['origen']
 assert sha(P/world/'config.cpp')==meta['project']
 assert not (out/'output'/model.name).exists()
 # Incorporate the final edge adjustment in the private staging tree too.
 staged=read(A/'agua03/agua.json');updated=read(A/'agua04/agua.json')
 for row in updated:
  old=next(r for r in staged if r['oid']==row['oid'])
  dest=P/row['name']
  assert dest.resolve().is_relative_to(P.resolve()) and sha(dest) in [old['compiled'],row['compiled']]
  if sha(dest)!=row['compiled']:
   src=A/'agua04/native/output'/dest.name;assert sha(src)==row['compiled']
   shutil.copyfile(src,dest)
  assert sha(dest)==row['compiled']
 cmd=cc.directory_command(P,out,model)
 assert sha(Path(cmd[0]))==meta['compiler']
 raw=cc.raw_command(cmd).replace(' -textures="'+str(out/'resources/baltic_trial')+'"','')
 del cmd[6];assert cmd==meta['cmd']
 logpath=out/'resumen.log'
 started=time.monotonic()
 with logpath.open('wb') as log:
  proc=sp.Popen(raw,executable=cmd[0],cwd=P,stdin=sp.DEVNULL,stdout=log,stderr=sp.STDOUT,creationflags=sp.CREATE_NO_WINDOW)
  print('compilación local de terreno',proc.pid)
  save(out/'proceso.json',dict(pid=proc.pid,entradas=sha(root/'inputs.json'),superficies=sha(A/'agua04/pbo.json'),hora=time.time()))
  code=proc.wait()
 dur=time.monotonic()-started;new=out/'output'/model.name
 print('rc',code,'segundos',round(dur,1),'out',new.is_file())
 assert code==0 and new.is_file()and new.stat().st_size>100_000_000
 save(out/'result.json',dict(wrp=str(new),sha256=sha(new),seconds=dur,inputs=sha(root/'inputs.json'),rc=code))
if __name__=='__main__':reconstruir()
