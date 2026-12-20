from piezas import *
import zipfile,shutil
P=Path(os.environ['PAS_HOME'])
PR=Path(os.environ['PAS_DEST'])
co=Path(os.environ['BALTIC_C'])
refm=read(O/'Baltic-Riberas.json')
assert refm['mapa']=='6c95813e183e4f8e33119abc68f83fef87264e35873272a8aaa13a009c54056a'
rows0=read(DEST/'evidencia/agua.json')
baseg=g0.copy()
with np.load(DEST/'evidencia/cambios.npz')as diff:
 assert np.array_equal(baseg.flat[diff['nodo']],diff['antes'])
 baseg.flat[diff['nodo']]=diff['ahora']
assert hashlib.sha256(baseg.tobytes()).hexdigest()==refm['controles']['altura_sha']
def layers0():
 d=[{},{}]
 for a in rows0:
  path=DEST/'agua/odol'/Path(a['name']).name
  assert sha(path)==a['compiled']
  for m,t in zip(d,fromfile(path,np.array(a['pose']))):m[a['oid']]=t
 return [Visual(k,h)for k,h in zip(['contacto','vista'],d)]
casos={k:v for k,v in refm['uniones'].items() if not v['contacto']['unida']}
ventanas={'Z1':(1428,1158,44),'SU':(8430,7566,66),'SA':(5988,4482,66),'LE':(5652,5394,66),'VR':(5112,5820,66),'P':(2041,5273,66)}
hard=['firme','tren','apoyos','reserva','humedal','ambiental','navegable']
freeze=np.logical_or.reduce([fixed[k]for k in hard])
def top(db,k):
 return db.local('laminas',*ventanas[k])
def limits():
 db,v=layers0()
 for k,a in casos.items():
  x,z,r=ventanas[k]
  t,idx=db.local('laminas',x,z,r,True)
  b=db.local('lechos',x,z,r)
  line=np.linspace(a['ini'],a['fin'],501)
  h0=suelo(baseg,*line.T)
  h1=lamina(b,line)
  print(k,a['n'],'xz',line[[0,-1]].round(2).ravel(),'h',np.round([h0[0],h0.max(),h0[-1]],3),'grava',np.max(h1).round(2),'lam',heights(t,line[[0,-1]]).round(3))
  print('       tramos',[(key,round(float(a['metros']*m[where(*line.T)].mean()),2))for key,m in fixed.items() if key!='intacto' and m[where(*line.T)].any()])
  for xy in line[[0,-1]]:
   cand=[(int(i),str(names[fijos['model'][fijos['ids']==i][0]])[:48],np.round(t[idx==i][:,:,1].min(),3).item(),np.round(t[idx==i][:,:,1].max(),3).item())for i in np.unique(idx) if area(flat(t[idx==i])).distance(sh.Point(xy))<.05]
   print(cand[:3])
if __name__=='__main__':limits()
