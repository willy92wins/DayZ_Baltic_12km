from conservar51 import *
def writeview():
 perfil=D/'R/perfiles'
 info=read(perfil/'indice.json')
 items=[]
 notes0={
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
 assert len(items)==28
 text=(D/'planta51.html').read_text('utf8')
 out=D/'R/perfiles/Baltic-Riberas51-Perfiles.html'
 write(out,text.replace('@@DATA@@',json.dumps(info,ensure_ascii=False,separators=(',',':'),allow_nan=False).replace('<',r'\u003c')).encode('utf-8'))
 print(out,out.stat().st_size)
if __name__=='__main__':writeview()
