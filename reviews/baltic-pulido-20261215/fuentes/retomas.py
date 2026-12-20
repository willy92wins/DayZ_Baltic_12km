from paradas import *
def next_run():
 base={q['id']:q for q in read(P/'ruta44.json')}
 # La cámara del puente queda en la ribera occidental y fuera del voladizo.
 base['SUYDA']=findcam('SUYDA',8433,7558,None,(-1,.35),14)
 for tag in ['PLCURVA','ORE1','COMUNA']:
  row=base[tag];row['feet'],row['alts'][0]=row['alts'][0],row['feet']
 # Ver la curva desde el mismo lado del primer plano, y despejar el árbol del Orédezh.
 keys='ZALTO ZPUNTA ZCURVA LEMO HORMIGON LEMO2 T105 T106 SUYDA TPUENTE PLCURVA VRUDA LY1 LY2 LY3 ORE1 ORE3 TOS1 TOS2 TOS3 T101 T102 T104 A120 COMUNA'.split()
 rows=[base[k]for k in keys]
 save(P/'rutaE.json',rows)
 sites=read(P/'lugares.json')
 sites['HORMIGON'][1]='Lemovzha · Unión del brazo 53'
 sites['TOS1'][1]='Tosna · Unión de 13 m'
 sites['TOS2'][1]='Tosna · Unión de 8 m'
 save(P/'lugares.json',sites)
 print(len(rows),len(sites))
if __name__=='__main__':next_run()
