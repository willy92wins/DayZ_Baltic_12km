from pulido import *
import gzip,shutil
BASE=Path('E:/DayZ-Baltic-Build')
CA=BASE/'baltic-cauces-20261212'
def files():
 roots=[(Path(os.environ['BALTIC_BASE'])/'grava/odol',Path(os.environ['BALTIC_BASE'])/'grava/mlod')]
 roots.extend((d/'native/output',d/'project/baltic_stream_pilot')for d in CA.glob('rama*-stream*'))
 for q,n in [('baltic-channel-dry-banks-20261119','source-r1'),('baltic-final-channel-shoulders-20261120','source')]:
  roots.append((BASE/q/'native/output',BASE/q/n/'baltic_stream_pilot'))
 roots.append((BASE/'baltic-eastern-forest-stream-38-20261119/native-models/output',BASE/'baltic-eastern-forest-stream-38-20261119/source/source/baltic_stream_pilot'))
 d=BASE/'baltic-stream-gravel-finish-20261120/38'
 roots.append((d/'native/output',d/'source/baltic_stream_pilot'))
 return roots
def catalog():
 output={}
 for i in pool:
  n=model(i)
  if not n.startswith(('baltic_stream_pilot/cs_38p0_0_', 'baltic_stream_pilot/cs_65p0_0_')):continue
  name=Path(n).name
  for root,folder in files0:
   p=root/name;f=folder/name
   if not p.is_file():continue
   if not f.is_file():f=f.with_suffix('.p3d.gz')
   if not f.is_file():continue
   if sha(p)==code(data(n)):
    output[i]=str(f);break
  if i not in output:print('falta',i,name)
 save(P/'piloto.json',output)
 print(len(output),Counter(Path(x).parents[2].name for x in output.values()))
if __name__=='__main__':files0=files();catalog()
