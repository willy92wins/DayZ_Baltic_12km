from definir import *
from curso25 import c25,shell
from collections import defaultdict
grupos={
 'ZHEL':[16817669,16817686,16830688,16817687],
 'ZLAGO':[16817720,16817721,16817725],
 'TIG':[19399098,19399097,19395326,16828132,16828131,19395327,19395328,16828130,19395329],
 'TIGB':list(range(19395330,19395341))+list(range(16828133,16828144)),
 'GIRO':list(c25)+[16828843],
 'MGAS':[16823665],
 'ORER':[16820633],
 'OR113':[16830419],
 'KUREYA':[16819847],
 'LEMO':[16819810,16819811],
 'HORM':[16832289,16832288],
 'SABA':[16827273],
 'SABAE':[16819910,16819887],
 'SABAN':[16819886],
 'SUYDA':[19400239],
 'VRUDA':[16819577,19394396,19394397,19394395],
 'CHIOR':[16821215],
 'T101':[16823924,*range(16831516,16831522)],
 'T102':[16824012,16831530,16831528,16831529,16831524,16831526,16831527],
 'LY1':[16818683,16831015,16831016,16831017],
 'LY3':[16818731,16831011,16831014,16831012,16831013],
 'ORE2':[16820890,16820980],
 'ORE4':[16821867],
 'TOS1':[16822626,16831541,16831538,16831539,16831540],
 'TOS2':[16822583,16831543,16831544],
 'TOS3':[16831542],
 'PLC':[16817946]}
def choose():
 items=defaultdict(list)
 for k,ls in grupos.items():
  gs=[]
  for i in ls:
   if not i in catalog or not catalog[i]['axis']:print('invalid',i);continue
   if i in c25:continue
   g=prim(i)[0]
   if len(g):
    gs.append(g)
    l=odol(i).lods[0]
    ms=[l.materials[s.material_index].material_name.lower().split(chr(92))[-1] if s.material_index>=0 else '-' for s in l.sections if s.texture_index>=0 and visual(l.textures[s.texture_index].lower())]
    items[tuple(sorted(set(ms)))].append(i)
    if i not in hcat:print('absent',i)
  if gs:
   g=np.vstack(gs)
   print(k,len(ls),np.ptp(g[:,:,::2],axis=(0,1)).astype(int))
 print('sources',sum(map(len,grupos.values())))
 save(D/'matjos.json',{';'.join(k):l for k,l in items.items()})
 for a,b in items.items():print(a,len(b),b[:6])
if __name__=='__main__':choose()
