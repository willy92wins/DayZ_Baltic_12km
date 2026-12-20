from sectores import *
from entrega import folio
from importlib.util import spec_from_file_location,module_from_spec
def prueba(letra,lista):
 assert len(letra)==1 and letra.isascii()and letra.isalpha()
 src=F/'visor_banco.py'
 assert sha(src)=='1c116e57308fbacdf5bd16283010b0ddcff704441b15020767300235496b6843'
 os.environ['PAS_HOME']=str(D);os.environ['ORIG15']=str(w/'reviews/baltic-cierre-20261215')
 bank=put(D/'visor17.py',src.read_text('utf8').replace("'Baltic-Riberas51.json'","'Baltic-Margenes.json'").encode())
 spec=spec_from_file_location('visor17',bank);rv=module_from_spec(spec);spec.loader.exec_module(rv)
 sitios={v['id']:v for k in ('S','T','V') for v in read(F/('ruta'+k+'.json'))}
 tomas=[]
 for a in lista:
  r=sitios[a]
  for x,y,z in [r['feet']]+r.get('alts',[]):
   y0=alturas(np.asarray([x]),np.asarray([z]))[0]
   assert abs(y0-y)<.018,(a,y0,y)
  assert np.linalg.norm(np.array(r['target'])-cam[a]['target'])<.001
  assert np.linalg.norm((np.array(r['feet'])-cam[a]['feet'])[::2])<.08
  tomas.append(r)
 nombre='ruta'+letra+'.json';save(D/nombre,tomas)
 kit=D/('visita'+letra)
 if not kit.exists():rv.build(letra,kit.name,nombre)
 h=read(kit/'geo-views.json');p=read(h['mini']);q=read(D/letra/(folio+'.json'))
 assert sha(h['mini'])==h['pin'] and sha(kit/h['script'])==h['code'] and sha(h['archive'])==q['mapa']==h['package']
 assert p['graph']['wrp']==q['mundo']and p['graph']['addons']==q['archivos']and p['graph']['navigation']==A['malla']
 assert [row['id']for row in p['mission']['views']]==lista and p['mission']['terminal']=='END;'+str(len(lista))
 assert p['runtime']['closure']=='a90dc00941f207cbe55e5b5a08b6dd0772261cde982b4fcd00496cc6b8b3015a'
 print('Verificado',h['pin'][:12],h['code'][:12],h['package'][:12],lista)
if __name__=='__main__':prueba(sys.argv[1],sys.argv[2:]or 'ZS ZT ZPUNTA ZALTO ZLADO ZGIRO SABA SB KR TI TN MGC'.split())
