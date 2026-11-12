"""Material review integration: read-only prelaunch alias and contract guards."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from consume import *
dep=read(ROOT/'deployment.json');c=read(check(dep['contract']));verify_contract(c)
need(sha(Path(__file__).resolve().parent/'init.c')==c['init_sha256'],'INSTRUMENT_SOURCE')
need('Ran 11 tests' in (ROOT/'tests-r0-process/stderr').read_text(),'PRIOR_TESTS')
lint=read(ROOT/'lint-r0-process/stdout');need(lint['status']=='PASS' and lint['info']['files_scanned']==1,'LINT')
review=read(HERE/'receipt.json');need(review['exit_code']==0 and not review['is_error'] and not review['source_changes'] and not review['permission_denials'],'REVIEW')
out={'status':'NATIVE_TERRAIN_PRELAUNCH_VERIFIED','contract':dep['contract'],'aliases':runtime_aliases(c),'review':pin(HERE/'receipt.json'),'instrument_changed':False,'scope':{'points':933,'corners':197,'cells':140},'review_fixes':['float32 coordinate serialization','RPT full tokens and servermod rejection','actual P alias and package hash binding','timestamp and separate script-log authority','offline coordinate boundary guard'],'review_dispositions':['B1 not reproduced: actual mod has exactly three PBO; guard now also before launch.','B4 not reproduced: identical chained ToLower succeeded in bridge capture; retain compiled instrument idiom.','F1 arbitrary 10x/10-cell threshold not adopted; retain predeclared finite-sample band, report exclusions and per-cell residuals.']};dump(ROOT/'prelaunch.json',out);print(json.dumps({'status':out['status'],'contract_sha256':dep['contract']['sha256']}))
