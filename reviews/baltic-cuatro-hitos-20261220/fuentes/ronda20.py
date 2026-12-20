"""Generar la pareja nativa de sectores, leer sus diferencias y medir los pasos."""
from cuatro import *
import subprocess as sp
def paso(*cmd):
 print('>',*cmd,flush=True)
 sp.run([sys.executable,'-B','-X','utf8','-u',*cmd],cwd=F,check=True)
if __name__=='__main__':
 n=int(sys.argv[1]);assert 4<=n<=90
 plan='verde%02d'%(n+1);cuatro='terrenos%02d'%n;siete='amplio%02d'%n
 paso('trasplante20.py',plan)
 assert read(Z/plan/'obra.json')['control_ampliado']==siete
 paso('-c',f'from relanzar20 import sector;sector("{cuatro}","terrenos03",4,"{plan}");sector("{siete}","amplio03",7,"{plan}")')
 paso('mundo20.py',cuatro,plan)
 os.environ['BALTIC_SECTOR']=cuatro
 paso('rutas20.py','recorridos.json')
