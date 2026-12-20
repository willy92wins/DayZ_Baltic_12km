from orientar import *
def paso(ruta,escena,h,real):
 a=analisis_acceso(escena,h,obstaculos()if real else None,.27 if real else .32)
 assert len(a['exteriores'])==172 and not a['incidencias']
 (D0/ruta).write_bytes(enc(a))
def aplicar(desde=None):
 congelar()
 nueva=corregir_plantas(cambios())if not desde else [Pieza(**p)for p in read(D0/desde)]
 h,g=firme()
 paso('nuevo_paso.json',nueva,h,False)
 repasar(nueva)
 li=traer()
 paso('transito.json',li,h,True)
 revision('B')
 assert not any(read(D0/'ramasB.json').values())
 montar.trabajo()
 inc,hit,puertas=revision_plantas(li,h,{t['ref']:t for t in read(D0/'implantar.json')})
 assert not inc and not hit and not puertas
if __name__=='__main__':aplicar(*sys.argv[1:])
