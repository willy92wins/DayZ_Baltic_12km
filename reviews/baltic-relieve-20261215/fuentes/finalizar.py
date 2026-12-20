from rematar import *
import shutil
def main():
 b=sys.argv[1];r=D/b;src=D/'salida'
 r.mkdir(exist_ok=True)
 nombre=['tren1','canal1','borde1','ore1','baseA2','junta1','seca1','vruda1','vado1','aliso2','resal1',*sys.argv[2:]]
 cat=catalogo(nombre)
 cf=read(src/'grupo.json')
 assert {k:v for k,v in cf.items() if 'path'in v and int(k) in cat and (cat[int(k)].get('path')!=v['path']or cat[int(k)].get('world_space')!=v.get('world_space'))}=={}
 for f in ('terreno.json','baltic_trial.wrp'):
  if not (r/f).exists():os.link(src/f,r/f)
  assert (r/f).samefile(src/f)
 print('caja, cota superior en GiB',sum(p.stat().st_size for p in D.rglob('*') if p.is_file())/2**30)
 preparar(b,nombre)
if __name__=='__main__':main()
