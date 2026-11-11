import hashlib,json,sys
from pathlib import Path
WORK=Path(__file__).resolve().parents[2]
ROOT=Path(r'E:\DayZ-Baltic-Build\baltic-resume-20261111\direct-native-execution')

def main():
    review_config='--review-config' in sys.argv
    source=WORK/'tools/road_direct_probe'
    review=WORK/'reviews/baltic-direct-binarize-20261111'
    if not review_config:
        receipt=json.loads((review/'receipt.json').read_bytes())
        assert receipt['exit_code']==0 and not receipt['is_error'] and not receipt['source_changes']
        assert (review/'reception.md').is_file()
        frozen=ROOT/'execution-source';frozen.mkdir(exist_ok=False);pins={}
        for name in ['probe_direct.py','observe_direct.py','run_direct.py','test_direct.py','contract.json']:
            data=(source/name).read_bytes();(frozen/name).write_bytes(data)
            pins[name]=hashlib.sha256(data).hexdigest()
            assert hashlib.sha256((frozen/name).read_bytes()).hexdigest()==pins[name]
        (ROOT/'frozen-sha256.json').write_text(json.dumps(pins,indent=2),encoding='utf-8')
        source=frozen
        for name in ['receipt.json','review.md','reception.md']:(ROOT/name).write_bytes((review/name).read_bytes())
    cfg={'out':str(ROOT/'run'),'contract':str(source/'contract.json'),
         'contract_sha256':hashlib.sha256((source/'contract.json').read_bytes()).hexdigest()}
    for role,name in [('producer','probe_direct.py'),('consumer','observe_direct.py')]:
        data=(source/name).read_bytes();cfg[role]={'path':str(source/name),'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
    name='config-review.json' if review_config else 'config-final.json'
    with (ROOT/name).open('x',encoding='utf-8') as stream:stream.write(json.dumps(cfg,indent=2))
    print(json.dumps({'config':str(ROOT/name),'contract_sha256':cfg['contract_sha256']}))

if __name__=='__main__':main()
