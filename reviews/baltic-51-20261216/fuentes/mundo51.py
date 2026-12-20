from suelo51 import *
micros=Path(r'E:\codex-tmp\baltic-natural-1512\micros')
assert sha(micros/'lzokay/lzokay.pyd')=='b902460a36f966e675685a4d2cd57e3d4b2cf3bd6b1bfd50c22f26834b432462'
sys.path.insert(0,str(micros))
import lzokay
def cab(f):
 h=f.open('rb').read(32<<20)
 inv=code(b''.join(n.encode('ascii')+b'\0'for n in sorted(names)))
 assert vv.LARGE_MODEL_INVENTORIES.setdefault(len(names),inv)==inv
 v=vv.world_sections(h,f.stat().st_size)[0];assert v['count']==len(tab) and v['names']==names
 sections=v['sections']
 assert list(sections)[-1]=='height'
 cut=sum(map(len,sections.values()))
 return h,v,cut
def run(root):
 objetos()
 src=B/'baltic_trial.wrp';assert sha(src)==A['mundo'];target=root/src.name;root.mkdir(exist_ok=True)
 h,v,cut=cab(src)
 assert np.array_equal(v['heights'],h0)
 block=lzokay.compress(ground[::-1].tobytes());assert lzokay.decompress(block,ground.nbytes)==ground[::-1].tobytes()
 if not target.is_file():
  with src.open('rb') as f,target.open('xb') as z:
   z.write(h[:cut-len(v['sections']['height'])]);z.write(block);f.seek(cut);shutil.copyfileobj(f,z,4<<20)
 h2,v2,c2=cab(target)
 assert np.array_equal(ground,v2['heights'])
 for k,r in v['sections'].items():
  if k!='height':assert v2['sections'][k]==r
 digest=hashlib.sha256()
 with src.open('rb')as a,target.open('rb')as b:
  a.seek(cut);b.seek(c2)
  while True:
   x=a.read(2<<20);assert b.read(2<<20)==x
   if not x:break
   digest.update(x)
 assert np.count_nonzero(h0!=ground)==len(nodos)
 info=dict(antes=sha(src),despues=sha(target),objetos=len(tab),resto=digest.hexdigest(),corteJ=cut,corteK=c2,nodos=[[x,z,float(h0[2047-z//6,x//6]),float(ground[2047-z//6,x//6])]for x,z,t in nodos],plantas_desplazadas=0,preservadas=sum(int((h0==ground).sum())for _ in range(1)))
 save(root/'mundo.json',info);print(info)
if __name__=='__main__':run(D/sys.argv[1])
