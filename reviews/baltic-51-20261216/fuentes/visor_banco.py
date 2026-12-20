from pathlib import Path
import json,sys,zipfile,io,os,hashlib,copy,re
P=Path(os.environ['PAS_HOME'])
base=Path(os.environ['ORIG15']);k=base/'visita484'
def read(p):return json.loads(Path(p).read_bytes())
def code(b):return hashlib.sha256(b).hexdigest()
def sha(p):return hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
def enc(q):return (json.dumps(q,ensure_ascii=False,indent=2)+'\n').encode()
def replace(s,a,b):
 assert s.count(a)==1,(a,s.count(a));return s.replace(a,b)
def line(s,needle,r):
 old,=[l for l in s.splitlines()if needle in l];return replace(s,old,r)
def build(box,bx,route):
 dest=P/bx;lab=bx[-1]
 assert lab.isalnum()
 data=P/box/'Baltic-Riberas51.json';q=read(data);source=sha(data);suffix=source[:12]
 a=data.with_suffix('.zip');assert sha(a)==q['mapa']
 pref=read(k/'geo-views.json');assert sha(k/pref['script'])==pref['code']
 old=read(Path(pref['mini']));assert sha(Path(pref['mini']))==pref['pin']
 m=copy.deepcopy(old['mission']);g=copy.deepcopy(old['graph'])
 assert g['wrp']==q['malla_generada_con_mundo'] and g['navigation']==q['malla'] and q['malla_corresponde_a_este_mundo']==False
 assert q['mundo']!=g['wrp'] and q['mundo']==q['terreno']['wrp'] and q['mundo']==sha(data.parent/'baltic_trial.wrp')
 g.update(wrp=q['mundo'],navigation_generation_bound_to_wrp=False,navigation_source_wrp=q['malla_generada_con_mundo'],graph_use='VISUAL_ONLY',unchanged=q['pbo']['narva_trial.pbo']['conservados'])
 prev=g['source'][:12];package=q['mapa'];pin0=m['files']['sites.csv']
 g.update(source=source,package=package,parent=q['padre'],addons=q['archivos'],mod=g['mod'].replace(prev,suffix),mapped=g['mapped'].replace(prev,suffix),reused_navmesh=True)
 arc=k/('items-'+old['files_pin'][:12]+'.zip');assert sha(arc)==old['files_pin']
 with zipfile.ZipFile(arc)as z:
  init=z.read('init.c').decode();first=z.read('sites.csv').decode().split(';')[1]
 assert code(init.encode())==m['files']['init.c']
 places=read(P/route);n=len(places)
 assert len(set(q['id']for q in places))==n
 def fmt(v):return ' '.join(f'{u:.8f}'for u in v)
 sites=''.join(v['id']+';'+fmt(v['feet'])+';'+fmt(v['target'])+';'+v['id']+'\n' for v in places).encode('ascii')
 header=f'BALTIC_VISTA;{suffix};BalticTrial;{code(sites)};{n}'
 init=replace(init,m['header'],header)
 init=replace(init,first,fmt(places[0]['feet']))
 init=replace(init,'m_Sites.Count() != 4',f'm_Sites.Count() != {n}')
 init=replace(init,'END;4',f'END;{n}')
 assert init.count(prev+'g')==2
 init=init.replace(prev+'g',suffix+lab)
 init=replace(init,'elapsed < 32000','elapsed < 26700').replace('elapsed >= 8000','elapsed >= 6500')
 # Si el motor rechaza una posición, usar otro punto seco del mismo encuadre.
 alt=['        if (!Safe(anchor))','        {']
 for j,t in enumerate(places):
  for b in t.get('alts',[]):
   alt.append(f'            if (m_Index == {j} && !Safe(anchor)) anchor = "{fmt(b)}";')
 alt+=['        }']
 init=replace(init,'        vector look = parts[2].ToVector();','\n'.join(alt))
 # Si todas las posiciones de un lugar fallan, se registra el punto para otra visita.
 skip='''
    void OmitSite(string tag, string why)
    {
        Trace("OMIT;" + tag + ";" + why);
        m_Start = -1;
        m_Repositioned = false;
        m_ReadyLogged = false;
        m_Index++;
        if (m_Index == m_Sites.Count())
        {
            Trace("END;'''+str(n)+'''");
            m_Done = true;
        }
    }

'''
 init=replace(init,'    override void OnUpdate(float timeslice)',skip+'    override void OnUpdate(float timeslice)')
 for reason in ('SURFACE','DRIFT','FEET','END_FEET'):
  init=replace(init,'StopVisit("'+reason+'")','OmitSite(parts[0], "'+reason+'")')
 files={'init.c':init.encode(),'sites.csv':sites}
 m.update(wrp=q['mundo'],graph=code(enc(g)),source=source,package=package,mission=m['mission'].replace(prev+'g',suffix+lab),log=m['log'].replace(prev+'g',suffix+lab),header=header,views=[{a:v[a]for a in ('id','feet','target')}for v in places],terminal='END;'+str(n),files={k:code(b)for k,b in files.items()})
 runner=(k/pref['script']).read_text('utf8')
 oldclosure=old['runtime']['closure'];assert oldclosure.startswith('c721fef0')
 old['runtime']['closure']='a90dc00941f207cbe55e5b5a08b6dd0772261cde982b4fcd00496cc6b8b3015a'
 runner=replace(runner,oldclosure,old['runtime']['closure'])
 oldbase=(base/'visita/probar_geom_13f17ae68956.py').read_text('utf8')
 runner=runner[:runner.index('def stage()')]+oldbase[oldbase.index('def stage()'):oldbase.index('def event(')]+runner[runner.index('def event('):]
 runner=line(runner,'check(g==',f"    check(g=={g!r},'pinned Recorrido')")
 runner=line(runner,"check(set(g[",f"    check(set(g['addons'])==set(b.pins) and all(tech(v) for v in g['addons'].values()) and g['addons']=={g['addons']!r},'map list')")
 runner=line(runner,"if key=='views':check(entry==",f"    if key=='views':check(entry=={m!r},'views')")
 runner=replace(runner,"'END;4')","'END;"+str(n)+"')")
 runner=runner.replace("suffix+'g'","suffix+'"+lab+"'").replace("'views':580","'views':"+str(255+33*n))
 runner=replace(runner,"    shot=entry['views'][len(seen)]","    shot=next(q for q in entry['views'] if q['id']==ident)")
 runner=replace(runner,"    await asyncio.sleep(2.5)","    await asyncio.sleep(1.7)")
 runner=replace(runner,"    await asyncio.sleep(5)\n    succeeded","    await asyncio.sleep(3.6)\n    succeeded")
 runner=replace(runner,"if j:await asyncio.sleep(5)","if j:await asyncio.sleep(2)")
 runner=runner.replace('Baltic Cauce ','Baltic Recorrido ')
 runner=replace(runner,'for i in range(24):','for i in range(60 if not first else 24):')
 runner=replace(runner,'if i>=23:raise','if i>=(59 if not first else 23):raise')
 content=io.BytesIO()
 with zipfile.ZipFile(content,'w')as z:
  for key,b in {**files,'graph.json':enc(g),'mission.json':enc(m)}.items():z.writestr(zipfile.ZipInfo(key,(2026,12,15,0,0,0)),b)
 raw=content.getvalue();items=code(raw)
 spec=enc(dict(task='views',graph=g,graph_pin=code(enc(g)),mission=m,mission_pin=code(enc(m)),files_pin=items,runtime=old['runtime']))
 pin=code(spec);mini=dest/('mini-'+pin[:12]+'.json')
 rb=runner.encode();fp=code(rb);name='probar_geom_'+fp[:12]+'.py'
 link=(k/'enlace.py').read_text('utf8').replace(pref['code'],fp).replace('BalticCauce15-','BalticRibera15-').replace('Baltic Zhelcha,','Baltic Natural,')
 link=replace(link,"need(box==dict(occupied=True,reason='box_reserved',holder_present=True),'escritorio ocupado sin reserva')","need(box in [dict(occupied=True,reason=reason,holder_present=True) for reason in ('box_reserved','dayz')],'escritorio ocupado sin reserva')")
 rec=(k/'recibir.py').read_text('utf8')
 dest.mkdir(exist_ok=False)
 for key,t in [('enlace.py',link),('recibir.py',rec),(name,runner)]:
  compile(t,key,'exec');(dest/key).write_bytes(t.encode())
 mini.write_bytes(spec);(dest/('items-'+items[:12]+'.zip')).write_bytes(raw)
 (dest/'geo-views.json').write_bytes(enc(dict(mini=str(mini),pin=pin,script=name,code=fp,source=source,archive=str(a),package=package)))
 print(pin[:12],fp[:12],m['log'],n)
if __name__=='__main__':build(*sys.argv[1:])
