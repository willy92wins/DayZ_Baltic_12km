from rural import *
def extension():
 group={a['id']:a for a in read(D/'muestras.json')}
 lst=[]
 for ide,i,L in [('N01',3,736),('N02',3,848),('N03',25,3610),('N04',25,3878),('N05',49,732),('N06',50,1618),('N07',50,1950),('N08',68,170),('N09',68,383),('N10',68,1170),('N11',68,1511),('N12',84,339),('N13',84,472),('N14',89,60),('N15',89,222),('N16',105,250)]:
  p=equi(ejes[i],.8);s=cum(p);x=p[np.argmin(abs(s-L))]
  r=ruta_rural(ide,x,None,465,'desvio','solo_firme',15,False,False,True)
  if r:r.update(procedencia=i,km=L);lst.append(r)
  else:print(ide,'sin entrada',flush=True)
 for args in [
 ('S13c',group['S13b']['p'][-1],group['S14d']['p'][-1],500,'senda','cualquiera',4),
 ('S13d',[1392,2028],group['S14c']['p'][-1],490,'senda','cualquiera',4),
 ('S14e',[3670,1060],group['S14c']['p'][-1],490,'senda','cualquiera',4),
 ('S14f',group['S14d']['p'][-1],group['S14c']['p'][-1],490,'senda','cualquiera',4),
 ('S12d',[11604,5688],None,500,'costa','cualquiera',25,True),
 ('S12e',[9730,5420],None,1200,'monte'),
 ('S12f',[9830,3510],None,1200,'monte'),
 ('S06e',[4760,7830],None,560,'monte'),
 ('S06f',[5870,7580],None,650,'monte'),
 ('S06g',[5500,7140],None,500,'monte'),
 ('S06h',[4730,6740],None,570,'senda'),
 ('S07d',[6970,6660],None,650,'monte'),
 ('S08d',[9280,7160],None,620,'senda'),
 ('S08e',[10650,9230],None,640,'senda'),
 ('S09d',[1220,4280],None,800,'costa','cualquiera',25,True),
 ('S09e',[1290,4730],None,900,'costa','cualquiera',25,True),
 ('S09f',[2560,4750],None,490,'senda'),
 ('S10e',[3950,4920],None,760,'senda'),
 ('S10f',[5770,3870],None,750,'senda'),
 ('S11f',[9120,6060],None,1260,'reserva'),
 ('S15d',[6924,2400],[7112,2876],450,'senda','cualquiera',18),
 ('S15e',[7880,1040],[9480,1560],520,'senda'),
 ('S03e',[7542,11102],None,660,'costa','cualquiera',25,True),
 ('S03f',[7320,9530],None,740,'senda','cualquiera',25,True),
 ('S02e',[5900,9350],None,600,'monte')]:
  r=ruta_rural(*args)
  if r:lst.append(r)
  else:print(args[0],'sin ruta',flush=True)
 for t in lst:
  m=t['geo']
  print(t['id'],np.rint(t['p'][[0,-1]]).astype(int).tolist(),round(m['longitud']),*[round(float(m[k]),2)for k in ['maxima','p95']],m['agua'],int(m['húmedo']),m['reserva'],flush=True)
 (D/'extension.json').write_bytes(enc(lst))
if __name__=='__main__':extension()
