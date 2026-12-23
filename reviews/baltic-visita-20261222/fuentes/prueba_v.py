"""Misión efímera. No se incluye en el paquete del jugador."""
from lote_v import *
from lente_v import world
BASE_GAME=Path('C:/Program Files (x86)/Steam/steamapps/common')
MODS=BASE_GAME/'DayZ/!Workshop'
MISSIONS=BASE_GAME/'DayZServer/mpmissions'
def punto(p):
 return ' '.join('%.7f'%x for x in p)
def mision(r):
 orig=(T0/'visita64/mision/init.c').read_text('utf-8-sig')
 cab=orig[orig.index('void main()'):orig.index('// Temporal.')]
 # Visita manual. El jugador manda en todo momento. Sin bucle, teclas, cámaras o ciclos de puertas.
 return cab+'Mission CreateCustomMission(string path) { return new MissionServer(); }\n'
def preparar(name):
 r=caja(name);paths,pins=rutas(r);assert pins==read(r/'pines.json')
 h=sha(r/'pines.json')[:12]
 mission=output(r/'prueba/init.c',mision(r))
 control=sha(mission)
 mod='@Baltic_Visita_'+h
 mis='Baltic_V_'+control[:12]+'.BalticTrial'
 foto=read(F/'camaras.json')
 inicio=(T0/'visita64/mision/sites.csv').read_text('utf-8-sig').splitlines()
 assert len(inicio)==44
 todo={}
 for j,k in enumerate(KS):
  cfg=raiz(k)/'obra/Fuente'/pref(k)/'config.cpp'
  cls=re.search(r'class\s+(Land_[A-Za-z0-9_]+)\s*:\s*HouseNoDestruct',cfg.read_text('utf-8-sig'),re.I)[1]
  assert cls.lower()==REG[k]['clase'].lower()
  vid,x,y,_=inicio[4*j].split(';')
  p=A(list(map(float,x.split())));p[1]+=1.64
  loc=dict(general=[p,list(map(float,y.split())),73])
  loc.update({tag:[world(k,o),world(k,tar),f]for tag,(o,tar,f)in foto[k].items()})
  todo[k]=dict(origen=REG[k]['origen'],clase=cls,hojas=len(registro(k)['puertas']),accesos=len({p['paso']for p in registro(k)['puertas']}),pie=[float(z)for z in inicio[4*j+1].split(';')[1].split()],vistas=loc)
 act=dict(build=name,mapa=h,mod=mod,mision=mis,init=control,ruta=MISSIONS/mis,carpeta=MODS/mod,viaje=todo)
 save(r/'prueba.json',act)
 print(name,mod,mis,sum(len(q['vistas']) for q in todo.values()),flush=True)
 return act
def verificar_dir(p,b):
 assert p.parent==b and p.resolve()==p and b.resolve()==b and not p.is_symlink() and not p.is_junction()
def instalar(name,accion):
 r=caja(name);info=read(r/'prueba.json');rutas_b,pins=rutas(r)
 assert pins==read(r/'pines.json') and all(sha(f)==pins[n]for n,f in rutas_b.items())
 h=sha(r/'pines.json')[:12];init=r/'prueba/init.c';h2=sha(init)
 mod=MODS/('@Baltic_Visita_'+h);mis=MISSIONS/('Baltic_V_'+h2[:12]+'.BalticTrial')
 assert mod==Path(info['carpeta'])and mis==Path(info['ruta'])and h2==info['init']
 verificar_dir(mod,MODS);verificar_dir(mis,MISSIONS)
 addon=mod/'Addons';verificar_dir(addon,mod)
 archivos={**{addon/n:p for n,p in rutas_b.items()},mis/'init.c':init}
 if accion=='instalar':
  for directorio in (mis,mod,addon):
   directorio.mkdir(exist_ok=True)
  for dst,src in archivos.items():
   if dst.exists():
    assert not dst.is_symlink() and sha(dst)==sha(src)
   else:
    with src.open('rb') as f,dst.open('xb') as g:shutil.copyfileobj(f,g,1024*1024)
 assert set(addon.iterdir())==set(archivos)-{mis/'init.c'} and list(mod.iterdir())==[addon]
 for p in archivos:assert p.resolve()==p and not p.is_symlink()and p.stat().st_nlink==1
 assert sha(mis/'init.c')==h2
 efectivos={n:sha(addon/n)for n in pins}
 assert efectivos==pins
 save(r/'instalacion.json',dict(mapa=h,pbo=efectivos,mision=h2,mod=mod.name))
 print('Releídos en el equipo de la visita',len(pins),'PBO',mod.name,'misión',h2[:12])
if __name__=='__main__':
 if len(sys.argv)==2:preparar(sys.argv[1])
 else:
  assert sys.argv[2]in ('instalar','comprobar')
  instalar(*sys.argv[1:])