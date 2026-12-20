from respaldo_u import *
if __name__=="__main__":
 dest=D/sys.argv[1]
 md=read(dest/'Baltic-Natural.json')
 assert sha(archivo/'edicion/Natural-V.zip')==read(archivo/'edicion/Natural-V.json')['sha256']
 assert read(archivo/'edicion/Natural-V.json')['mapa']==md['mapa']
 evidencias([dest.name],"")
 entrega(dest.name)
