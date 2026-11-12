from pathlib import Path
import hashlib,json
BASE=Path('E:/DayZ-Baltic-Build/baltic-resume-20261111')
ROOT=BASE/'bed-package-20261112';COMPILED=BASE/'bed-compiled-20261112'
BASELINE=Path('C:/Program Files (x86)/Steam/steamapps/common/DayZ/!Workshop/@BalticBridgeLod20261112/Addons/baltic_stream_pilot.pbo')
BASELINE_SHA='3d9550bfb3f27e3916b14579990c240c4aaf4d779e628658ec572cb2c806a2b6'
CANDIDATE=COMPILED/'run-r1/candidate/runtime-r3/consumed-r1.json';CANDIDATE_SHA='7c886970d24b51346cd8e1152ca37eb701dbbd8c2e8699a7b65b09d2be8eee88'
CONTROL=COMPILED/'run-r1/control/runtime-r3/consumed-r1.json';CONTROL_SHA='0bac679fce3117e716ccdaa5220bf4fd77a352fb315d030fc2c70577b764750d'
FILEBANK=Path('C:/Program Files (x86)/Steam/steamapps/common/DayZ Tools/Bin/PboUtils/FileBank.exe');FILEBANK_SHA='f89aaeb22421b9158fbbf173f75d52b6f3de69986cb462e58956c78da82c4caf'
READER_SHA='717b81469e0a799690d1586cd7a4492f079c3b2db626eec7e2815cd15896e062'
CONHOST=Path('C:/Windows/System32/conhost.exe');CONHOST_SHA='2266b396ef92534a2a2844438df043d4069a2ec47d4e464f55e8c1cd47124a98'
RUNTIME_MANIFEST=COMPILED/'execution-r0.json';RUNTIME_SHA='99b146151f3c84d112d3dad59c59651a6250df6444bf66b9d3b13e417f3b782c'
def need(ok,why):
    if not ok:raise ValueError(why)
def digest(data):return hashlib.sha256(data).hexdigest()
def sha(path):
    with Path(path).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def pin(path):return {'path':str(path),'bytes':Path(path).stat().st_size,'sha256':sha(path)}
def read(path,h):
    b=Path(path).read_bytes();need(digest(b)==h,'PIN:'+str(path));return json.loads(b)
def dump(path,value):
    with Path(path).open('x',encoding='utf-8') as f:json.dump(value,f,indent=2)
def inputs():
    a=read(CANDIDATE,CANDIDATE_SHA);b=read(CONTROL,CONTROL_SHA)
    for v in (a,b):need(v['status']=='COMPILED_BED_GEOMETRY_AND_POSE_VERIFIED' and len(v['models'])==8 and not v['pose_changes'],'COMPILED_GATE')
    need(not a['native_incomplete'],'CANDIDATE_NATIVE_INCOMPLETE')
    need(sha(BASELINE)==BASELINE_SHA and BASELINE.stat().st_size==17677518,'BASELINE')
    need(sha(FILEBANK)==FILEBANK_SHA,'FILEBANK_PIN')
    for v in (a,b):
        for m in v['models']:need(sha(m['compiled']['path'])==m['compiled']['sha256'],'ODOL_PIN')
    return a,b
