"""Read installed APIs/models and retain the exact preparation sources."""
from pathlib import Path
import hashlib
import json
import types
import time

HERE=Path(__file__).resolve().parent
WORK=HERE.parents[1]
ROOT=Path('E:/DayZ-Baltic-Build/baltic-resume-20261111/runtime-pivot-20261112')

def sha(data):return hashlib.sha256(data).hexdigest()

def pin(path):
    data=path.read_bytes()
    return {'path':str(path),'bytes':len(data),'sha256':sha(data)}

def save(path,value):
    with path.open('x',encoding='utf-8') as f:json.dump(value,f,indent=2)

def main():
    start=time.monotonic()
    dest=ROOT/'discovery';dest.mkdir(exist_ok=False)
    helper=WORK/'tools/playtest/attach_navmesh.py'
    module=types.ModuleType('read_archive');module.__file__=str(helper)
    exec(compile(helper.read_bytes(),str(helper),'exec'),module.__dict__)
    contract=json.loads((ROOT/'prepared/contract.json').read_bytes())
    records=[]
    for game in (Path('C:/Program Files (x86)/Steam/steamapps/common/DayZ'),Path('E:/SteamLibrary/steamapps/common/DayZ Exp')):
        scripts=game/'dta/scripts.pbo'
        raw,props,entries=module.read_pbo(scripts)
        assert sha(raw)=='09012cdae8c4ae2d478ca90f3e2e3f01e435f0f6945a63b7cae290e3ccdea28a'
        selected={}
        for name,data in entries.items():
            if name.lower() in ('1_core/proto/enentity.c','3_game/entities/object.c','3_game/global/game.c','3_game/surfaceinfo.c','3_game/constants.c','3_game/tools/jsonfileloader.c','5_mission/mission/missionserver.c'):
                selected[name]={'sha256':sha(data),'definitions':[(i+1,l) for i,l in enumerate(data.decode('utf-8-sig').splitlines()) if any(x in l for x in ('GetTransform(out','GetID();','GetShapeName();','ModelToWorld(','GetObjectsAtPosition3D(','GetSurface(','SurfaceRoadY3D(','class SurfaceDetection','Roadway','GetPlayers(','SaveFile(','LoadFile(','OnUpdate(float','CreateCharacter('))]}
        del raw,entries
        roads=game/'Addons/structures_roads.pbo'
        assert roads.stat().st_size<=536870912
        raw,props,entries=module.read_pbo(roads)
        names={n.replace('\\','/').lower():b for n,b in entries.items()}
        models=[]
        for obj in contract['objects']:
            name=obj['shape'][len('dz/structures/roads/'):]
            b=names[name]
            assert sha(b)==obj['model_sha256'],'INSTALLED_MODEL_CHANGED'
            models.append({'entry':name,'bytes':len(b),'sha256':sha(b)})
        records.append({'game':str(game),'scripts':pin(scripts),'definitions':selected,
                        'roads':{'path':str(roads),'bytes':len(raw),'sha256':sha(raw)},'models':models,'diag':pin(game/'DayZDiag_x64.exe')})
        del raw,entries,names
    bank=Path('C:/Program Files (x86)/Steam/steamapps/common/DayZ Tools/Bin/PboUtils/FileBank.exe')
    save(ROOT/'tool-pins.json',{'filebank_sha256':pin(bank)['sha256']})
    save(dest/'result.json',{'status':'INSTALLED_APIS_AND_MODELS_IDENTIFIED','records':records,
                            'preflight':'Host P: mounted; DZ present; Mods junction to installed !Workshop. Helper SyntaxError preserved in transcript; direct checks used.',
                            'filebank':pin(bank),'seconds':time.monotonic()-start,
                            'limits':['API declarations verified, native linkage still requires run.']})
    copies=dest/'source-r0';copies.mkdir()
    files={}
    for source in [*HERE.glob('*.py'),HERE/'init.c',WORK/'plans/baltic-road-pivot-runtime-20261112.md']:
        data=source.read_bytes();target=copies/source.name
        with target.open('xb') as f:f.write(data)
        assert target.read_bytes()==data
        files[str(source)]={'backup':str(target),'sha256':sha(data)}
    save(copies/'manifest.json',files)
    print(json.dumps({'status':'INSTALLED_APIS_AND_MODELS_IDENTIFIED','seconds':time.monotonic()-start,'files':len(files)}))

if __name__=='__main__':main()
