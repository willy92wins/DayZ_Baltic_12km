"""Consume changed faces, including body neighbours, without regenerating models."""
from pathlib import Path
import math,sys,time,zipfile
WORK=Path(__file__).resolve().parents[2];sys.path.insert(0,str(WORK/'tools/cap_surface_correction'))
from core import *
from geometry import face_measure
UNIT=BASE/'q11-native-slopes-20261112'

def main():
 start=time.monotonic();s=Inputs();p=read(ROOT/'product-r0/candidate.json');proof=read(ROOT/'consumed-r1.json');guard=read(ROOT/'integration/guards.json')
 need(sha(ROOT/'product-r0/candidate.json')=='ee5a2cbd853de84f141a2e5fdd38378185d819734c107dbb7840fde6cb854829' and sha(ROOT/'consumed-r1.json')=='8ab556e8c27e02027d40ae12ff37eb1b040b8c0ababf64107cbabb14cb322918' and sha(ROOT/'integration/guards.json')=='55cdb0e53331a25ab13c534949fafddbf9356120c48ceeb4572dc744ea0fbdff','SOURCE_PROOFS')
 inputs=[pin(Path(__file__)),pin(ROOT/'product-r0/candidate.json'),pin(ROOT/'consumed-r1.json'),pin(ROOT/'integration/guards.json'),pin(Path(s.scene['inputs']['terrain/heights.npz']['path']))]
 for m in p['models']:
  need(pin(Path(m['npz']['path']))==m['npz'],'NPZ');inputs+=[m['npz'],pin(Path(s.records[m['id']]['npz']))]
 backup=[]
 with zipfile.ZipFile(UNIT/'discovery-backup.zip','x',compression=zipfile.ZIP_DEFLATED,compresslevel=1) as z:
  for i,r in enumerate(inputs):name=f'{i:02d}/'+Path(r['path']).name;z.write(r['path'],name);backup.append({**r,'member':name})
 with zipfile.ZipFile(UNIT/'discovery-backup.zip') as z:
  for r in backup:
   with z.open(r['member']) as f:need(hashlib.file_digest(f,'sha256').hexdigest()==r['sha256'],'BACKUP')
 dump(UNIT/'discovery-backup.json',{'archive':pin(UNIT/'discovery-backup.zip'),'files':backup})
 cached={}
 for c in p['caps']:
  after=next(x for x in proof['caps'] if x['id']==c['id']);byface={r['face']:r for r in after['records']}
  for f in c['faces']:cached[c['id'],f['row']]=byface[f['face']]['max_after']
 rows=[];derived=0
 for model in p['models']:
  data=s.records[model['id']]['target']['data'];a=data['bed'][:,:3];b=loadz(model['npz']['path'])['bed'][:,:3]
  changed=np.flatnonzero(np.any(a!=b,axis=(1,2)));na=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]);nb=np.cross(b[:,1]-b[:,0],b[:,2]-b[:,0]);dot=(na*nb).sum(1)/(np.linalg.norm(na,axis=1)*np.linalg.norm(nb,axis=1))
  for row in changed:
   key=(model['id'],int(row));high=cached.get(key)
   if high is None:high=packed(face_measure(b[row],s.h,True)[0]);derived+=1
   slope=lambda n:math.degrees(math.atan2(np.linalg.norm(n[[0,2]]),abs(n[1])))
   rows.append({'id':key[0],'row':key[1],'category':str(data['source_category'][row]),'normal_dot':float(dot[row]),'slope_before_deg':slope(na[row]),'slope_after_deg':slope(nb[row]),'max_b_minus_h':high,'tri_after':b[row].tolist(),'from_prior_cap_proof':key in cached})
 flagged=[r for r in rows if r['normal_dot']<.95];need({(r['id'],r['row']) for r in flagged}=={(r['id'],r['row']) for r in guard['slopes']['rows']},'FLAGGED_CENSUS')
 for r in inputs:need(sha(r['path'])==r['sha256'],'INPUT_CHANGED')
 s.verify();result={'status':'CHANGED_SLOPES_SOURCE_MEASURED','inputs':inputs,'rows':rows,'changed_faces':len(rows),'flagged_faces':len(flagged),'new_body_measurements':derived,'max_b_minus_h_m':max(float(F(*r['max_b_minus_h'])) for r in rows),'flagged_max_b_minus_h_m':max(float(F(*r['max_b_minus_h'])) for r in flagged),'seconds':time.monotonic()-start,'limits':'Continuous SOURCE heights for both diagonals; native contact and locomotion not inferred.'};dump(UNIT/'discovery.json',result);print(json.dumps({k:v for k,v in result.items() if k not in ('inputs','rows')}),flush=True)
if __name__=='__main__':main()
