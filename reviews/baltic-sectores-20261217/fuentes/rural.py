from arcenes import *
def local(p,margen=50,hum0=False,exigir=None,pendiente=.155,orilla=False):
 q=np.array(p);i,j=celda(*q)
 n=int(margen/6)+1
 a=np.s_[max(i-n,0):i+n+1,max(j-n,0):j+n+1]
 ok=(agua[a]>=10)&(tren[a]>=9)&~rv[a]&(pend[a]<pendiente)&~campo['navegable'][a]&(h[a]>1.21)
 if not hum0:ok&=~hum[a]
 if orilla:ok&=agua[a]<29
 if exigir is not None:ok&=exigir[a]
 if not np.any(ok):return None
 x=np.column_stack(np.where(ok))[:,::-1]+[max(j-n,0),max(i-n,0)];c=x*[6,-6]+[0,N]
 dt=leng(c-q)+18*denso[a][ok]+8*abajo[a][ok]+25*pend[a][ok]+5*hum[a][ok]
 return c[np.argmin(dt)]
def ruta_rural(nombre,inicio,dest=None,amp=310,estilo='senda',fav='cualquiera',radio=25,playa=False,hum_ok=False,cerca=False):
 a=local(inicio,50,hum_ok,orilla=playa) if not cerca else np.asarray(inicio,float)
 if a is None:return
 dx=0 if dest is None else leng(dest-a)
 paso=3 if max(dx,amp)<750 else 6
 for humedo in (False,True):
  if hum_ok and not humedo: continue
  sal=hallar(a,[] if dest is None else [dest],amp, paso,humedo,prefer=fav,objetivo=dest,radio=radio)
  if sal:break
 if not sal:return
 camino=sal['p']
 if dest is not None and radio<4.9:camino=np.vstack([camino,dest])
 t,calc,sg=ruta(camino)
 r=dict(id=nombre,p=t,clase=sal['clase'],eje=sal['eje'],tipo=estilo,geo=calc,sigma=sg,origen=camino)
 return r
def proponer():
 entradas=[
 ('S02a',[6000,10320],None,640,'costa','cualquiera',25,True),
 ('S02b',[5370,10350],None,440,'costa','cualquiera',25,True),
 ('S02c',[4970,9410],None,550,'senda'),
 ('S03a',[7098,10458],None,240,'costa','cualquiera',25,True),
 ('S03b',[7820,11190],None,812,'senda'),
 ('S03c',[8220,11380],None,1020,'senda'),
 ('S03d',[8380,10005],None,450,'costa','cualquiera',25,True),
 ('S04a',[10812,10164],None,320,'costa','cualquiera',25,True),
 ('S04b',[10790,10420],None,570,'costa','cualquiera',25,True),
 ('S04c',[9616,10672],None,720,'senda'),
 ('S05a',[1902,7338],None,580,'costa','firme',25,True),
 ('S05b',[1122,6964],None,970,'senda'),
 ('S05c',[828,7098],[1122,6964],290,'costa','cualquiera',20,True),
 ('S05d',[3180,8780],None,290,'senda','firme'),
 ('S05e',[2142,6828],None,260,'senda','firme'),
 ('S06a',[3540,6450],None,300,'desvio','solo_firme'),
 ('S06b',[3580,6680],None,280,'desvio','solo_firme'),
 ('S06c',[5510,7440],None,900,'monte'),
 ('S06d',[4130,8880],None,770,'senda'),
 ('S07a',[6820,7920],None,450,'monte'),
 ('S07b',[7900,6750],None,430,'senda'),
 ('S07c',[7650,8530],None,500,'monte'),
 ('S08a',[10928,8990],None,430,'senda'),
 ('S08b',[9520,8380],None,400,'senda'),
 ('S08c',[10530,7130],None,620,'senda'),
 ('S09a',[1188,3246],None,200,'costa','cualquiera',25,True),
 ('S09b',[1160,4560],None,620,'costa','cualquiera',25,True),
 ('S09c',[2390,5180],None,640,'senda'),
 ('S10a',[3740,4850],None,580,'senda'),
 ('S10b',[5880,4000],None,630,'senda'),
 ('S10c',[4748,5397],None,265,'desvio','solo_firme'),
 ('S10d',[6540,4370],None,470,'desvio','solo_firme'),
 ('S11a',[7860,3780],None,650,'reserva'),
 ('S11b',[9010,4900],None,1200,'reserva'),
 ('S11c',[8450,6195],None,1000,'reserva'),
 ('S11d',[6192,3370],None,1150,'senda'),
 ('S12a',[11210,5400],None,620,'senda'),
 ('S12b',[11760,4120],None,550,'senda'),
 ('S12c',[10060,5860],None,820,'monte'),
 ('S13a',[1374,1902],[1284,3264],330,'costa','cualquiera',26,True),
 ('S13b',[1360,1870],[2130,870],310,'senda'),
 ('S14a',[5856,1433],[5093,584],450,'senda'),
 ('S14b',[5856,1433],[6850,2340],420,'senda'),
 ('S14c',[5856,1433],[4160,2170],480,'monte'),
 ('S14d',[5100,580],[3240,730],410,'senda'),
 ('S15a',[6850,2340],[7076,2810],330,'senda'),
 ('S15b',[7860,1220],[6850,2340],570,'senda'),
 ('S15c',[8670,2656],None,490,'senda'),
 ('S16a',[10740,894],None,1420,'costa','cualquiera',25,True),
 ('S16b',[11050,1380],None,930,'costa','cualquiera',25,True),
 ('S16c',[11310,1610],None,680,'costa','cualquiera',25,True),
 ('S16d',[9580,1570],None,1280,'senda')]
 hechos=[]
 for args in entradas:
  if len(sys.argv)>1 and args[0][:3]not in sys.argv[1:]:continue
  t=ruta_rural(*args)
  if not t:print(args[0],'sin ruta',flush=True);continue
  m=t['geo']
  print(t['id'],t['clase'],t['eje'],np.round(t['p'][0]).astype(int).tolist(),np.round(t['p'][-1]).astype(int).tolist(),round(m['longitud']),np.round([m['maxima'],m['p95'],m['vias']],2),m['agua'],int(m['húmedo']),m['reserva'],flush=True)
  hechos.append(t)
  (D/'muestras.json').write_bytes(enc(hechos))
if __name__=='__main__':proponer()
