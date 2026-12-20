from ribera_viva import *
def rehacer():
 actualiza()
 out={};a=opciones()
 for key in ['S13b','S13d','S14b','S14c','S10b','S12a','S12c','S15a','S15e','S13c','S14d','S15b','S16d']:
  q=a[key];inicio=q[0];fin=q[-1]
  if key=='S13b':inicio=a['S13a'][0]
  if key=='S13d':inicio=a['S13a'][114]
  if key=='S14b':fin=a['S15a'][0]
  if key=='S14d':inicio=a['S14a'][-1]
  if key=='S15a':fin=a['S15d'][-1]
  if key=='S15e':inicio=a['S15b'][0];fin=a['S16d'][0]
  if key=='S10b':inicio=[5880,4040]
  if key=='S12c':inicio=[9980,5562]
  radio=3.0
  if key in ['S10b','S12a','S12c']:fin=None
  for paso in [350,580,1050]:
   if fin is None and paso==350:continue
   r=ruta_rural(key,inicio,fin,paso,'senda','cualquiera',radio,False,False,True)
   if not r:continue
   m=r['geo']
   if m['agua'] or m['reserva'] or m['maxima']>.24:continue
   if m['longitud']>2*cum(q)[-1]+100:continue
   out[key]=r;break
  if key in out:
   t=r['p']
   print(key,'L',round(m['longitud']),'rampa',round(m['maxima'],2),'hum',round(m['húmedo']),t[0].round().astype(int).tolist(),t[-1].round().astype(int).tolist(),flush=True)
  else:print(key,'sin paso',flush=True)
 (D/'recalculo.json').write_bytes(enc(out))
if __name__=='__main__':rehacer()
