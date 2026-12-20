from visor_fluido import *
def elegir(fase,cam):
 ids={'V'+str(k).zfill(2)for k in cam};assert len(ids)==len(cam)
 for suf in ('','-sitios'):
  rows={}
  for k in ('B','D','E'):
   for c in read(D/('ruta'+k+'1'+suf+'.json')):rows[c['id']]=c
  assert ids<=set(rows)
  save(D/('ruta'+fase+'1'+suf+'.json'),[rows[i]for i in ('V'+str(k).zfill(2)for k in cam)])
 construir(fase+'1','visita'+fase,'ruta'+fase+'1.json')
if __name__=='__main__':elegir(sys.argv[1],list(map(int,sys.argv[2:])))
