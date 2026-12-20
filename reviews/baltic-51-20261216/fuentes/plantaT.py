from conservar51 import *
def writeview():
 perfil=D/'T/perfiles'
 info=read(perfil/'indice.json')
 items=[]
 notes0={
 'LYC':'La Lyuta forma una ese de 58,5 m. Mueve la sección hasta la parte más estrecha para comparar la anchura del fondo y la pendiente de las orillas.',
 'ZT':'El brazo inferior del Zhelcha recorre 45 m entre dos curvas. Fíjate en el borde interior del recodo suroeste. Sigue la transición entre la playa de grava y la orilla alta.',
 'MGC':'En la esquina oriental del Mgá la grava cubre el pico de la zona somera y deja paso por el sureste.',
 'TI':'Las dos entradas en punta del Tigoda quedan dentro de la curva. El corte permite observar la pendiente de la playa y del fondo.',
 'VCA':'Cruza el borde de la orilla de Vruda con un corte corto para ver el encuentro de la playa con el talud.',
 'SU':'El fondo ancho de la entrada enlaza con la corriente bajo el tren. El plano solo representa el terreno, la grava y el agua.',
 'GIRO25':'El 25b atraviesa diecisiete piezas de cauce. Mueve el corte a lo largo del meandro para seguir el fondo ancho y la transición hacia los taludes.',
 'T102':'Observa el agua junto a la punta de grava. Se rebajó la punta y se retiró una segunda lámina superpuesta.',
 'ZHEL':'Compara los ángulos del brazo junto a la isla. El plano deja ver la franja de agua que comunica ambos lados.',
 'ZEST':'La curva del Zhelcha ocupa el borde oriental. Prueba un corte oblicuo por la zona interior para leer el talud.',
 'ZLAGO':'Sigue la salida del río al lago. El plano permite revisar la boca desde el lado opuesto a la cámara.',
 'LEMO2':'El borde de grava se redondeó fuera del canal. La gráfica de perfil muestra cómo termina el talud junto al agua.',
 'SUYDA':'El plano deja a la vista el lecho que atraviesa la vía. Se excluye el balasto elevado del tren.',
 'ORER':'En el rápido se puede girar el corte siguiendo la corriente para distinguir la pendiente del río de la pendiente de las orillas.',
 'HORMIGON':'Compara la esquina del talud con las dos orillas que se abren junto al hormigón. La vista del perfil representa suelo, grava y agua.',
 'AL25':'En el interior de la curva se prolonga la grava para suavizar la unión con el talud. Desplaza la línea hasta la orilla de abajo.',
 'BA25':'Compara los dos ángulos rectos del trazado anterior con la nueva curva de 19 m. El centro del lecho se ensancha y la margen sur queda fuera del humedal.',
 'KR':'En estos 23 m de arroyo el agua terminaba por encima del lecho. Mueve la sección a lo largo de la curva y compara los dos bordes.',
 'LY3':'En la esquina nororiental del tramo, acerca el corte a la punta seca para comparar el radio de giro sin perder el paso en el centro.',
 'TOS1':'En esta zona había una interrupción de unos 13 m. El plano muestra la revisión de ambas márgenes después de enlazar el agua.',
 'TOS2':'El hueco original medía unos 8 m. Desliza los extremos para recorrer el borde del giro y ver la forma del lecho.'}
 for row in info['zonas']:
  k=row['id'];r=read(perfil/(k+'.json'));assert all(r[t]==v for t,v in row.items())
  r.update(note=notes0.get(k,'Usa «Cambios» para localizar el borde retocado y arrastra el corte a través del talud. El plano muestra un detalle del cauce, con el norte arriba.'))
  items.append(r)
 info['zonas']=items
 assert len(items)==34
 text=(D/'planta51.html').read_text('utf8')
 out=D/'T/perfiles/Baltic-Riberas51-Perfiles-T.html'
 write(out,text.replace('@@DATA@@',json.dumps(info,ensure_ascii=False,separators=(',',':'),allow_nan=False).replace('<',r'\u003c')).encode('utf-8'))
 print(out,out.stat().st_size)
if __name__=='__main__':writeview()
