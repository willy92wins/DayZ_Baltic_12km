from paradas import *
def final():
 base={q['id']:q for q in read(P/'ruta44.json')+read(P/'rutaG.json')}
 base['PLCURVA']=findcam('PLCURVA',2042.5,5273.5,None,(-1.,1.),11.3)
 keys='ZALTO ZPUNTA ZGIRO ZCURVA HORMIGON LEMO LEMO2 T105 T106 T106B TPUENTE SUYDA VRUDA PLCURVA SABA SABAE SABAN T101 T102 T104 COMUNA'.split()
 rows=[base[k]for k in keys]
 save(P/'rutaH.json',rows)
 print(len(rows))
if __name__=='__main__':final()
