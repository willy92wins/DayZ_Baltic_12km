from vista import *
from scipy.optimize import least_squares
# Puntos observados en el borde del agua o en el contacto de la grava con el talud.
# Son aproximaciones de pantalla, no se usan como cota del nuevo mapa.
borde={
 'SABA':[(741,444),(813,443),(897,455),(1007,470),(1185,497),(1325,541),(1460,554),(1570,575),(785,470),(929,504),(1031,539),(1150,597),(1328,678),(1451,718),(1561,763)],
 'ZS':[(58,383),(251,370),(374,366),(540,370),(685,392),(796,412),(916,448),(1091,488),(1209,480),(1280,469),(1440,445),(1550,435),(836,524),(1024,580),(1147,591),(1245,587),(1342,575),(1480,569),(1566,527)],
 'ZALTO':[(56,350),(267,322),(455,307),(592,311),(655,313),(758,307),(831,286),(788,249),(781,220),(972,243),(1025,288),(925,322),(858,367),(918,411),(1028,438),(1160,485),(1350,565),(1280,682),(1103,575),(906,519),(672,505),(470,534)],
 'ZPUNTA':[(129,565),(305,546),(430,543),(548,506),(620,466),(637,424),(632,378),(758,368),(863,410),(993,456),(1130,477),(1361,501),(1471,518)],
 'KR':[(28,734),(191,640),(345,596),(496,525),(680,476),(806,441),(1042,363),(1114,337),(1119,318),(110,853),(337,735),(461,648),(552,598)],
 'TI':[(157,340),(277,346),(441,352),(600,361),(700,374),(793,406),(902,464),(1050,506),(1264,530),(1523,569),(951,609),(1128,663),(1262,674),(1444,693),(575,431),(721,478),(818,556)]
}
def curvas(k,dist=.0):
 d=vista(k,L=43.,N=897)
 wet=d['w']>d['h']+dist
 def base(q,z):
  a=q&(ndi.binary_dilation(~q))
  p=np.stack([d['X'][a],z[a],d['Z'][a]],axis=1)
  return p
 agua=base(wet,d['w'])
 junta=base((d['g']>d['terra'])&~wet,d['h'])
 return agua,junta
def marca(k):
 q=np.array(borde[k])
 p=curvas(k)[0]
 def score(t):
  a=project(k,p,*t)
  sel=(a[:,2]>.01)&(a[:,2]<26.)
  dst=cKDTree(a[sel,:2]).query(q)[0]
  return np.r_[dst,(np.asarray(t)-[83.,1.454,0,0])*[.48,24.,.69,.67]]
 def best(t):return np.sum(np.minimum(abs(score(t))**1.25,92.))
 candidates=sorted((best([a,e,0.,0.]),a,e)for a in range(72,105,2)for e in [1.32,1.51,1.68])
 ini=[candidates[0][1],candidates[0][2],0.,0.]
 from scipy.optimize import minimize
 sr=minimize(best,ini,method='Powell',bounds=((73.,102.),(1.25,1.77),(-8.,8.),(-8.,8.)),options={'maxiter':12,'xtol':.02})
 print(k,'mad', np.median(score([83.,1.48,0.,0.])[:-4]).round(2),'->',np.median(score(sr.x)[:-4]).round(2),np.round(sr.x,2),np.round(score(sr.x)[:-4]).astype(int),flush=True)
 return sr.x
if __name__=='__main__':
 for k in sys.argv[1:]:
  t=marca(k)
  save(D/f'fit{ k }.json',t.tolist())
