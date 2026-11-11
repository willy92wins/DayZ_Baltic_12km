"""Independent OS check: terminating the observer retires its debug chain."""
from pathlib import Path
import json
import subprocess
import sys
import time

sys.path.insert(0, 'E:/DayZ-Baltic-Build/shape-repair-20261025/dry-road-build-dependencies-20261028')
import psutil

root = Path(r'E:/DayZ-Baltic-Build/baltic-resume-20261111/debug-observer-parent-exit')
root.mkdir(exist_ok=False)
fixture = root/'sleeper.py'
fixture.write_text('import subprocess,sys,os,json,time\n'
                   'p=subprocess.Popen([sys.executable,"-I","-B","-c","import time;time.sleep(60)"])\n'
                   'open("marker.json","w").write(json.dumps([os.getpid(),p.pid]))\n'
                   'time.sleep(60)\n')
observer = Path(__file__).with_name('debug_process.py').resolve()
code = ('import importlib.util;from pathlib import Path;'
        f's=importlib.util.spec_from_file_location("observe",{str(observer)!r});'
        'm=importlib.util.module_from_spec(s);s.loader.exec_module(m);'
        f'm.run([{sys._base_executable!r},"-I","-B",{str(fixture)!r}],'
        f'Path({str(root)!r}),Path({str(root / "events")!r}),40,lambda r,p:None)')
owned = []
with (root/'driver.stdout').open('wb') as out, (root/'driver.stderr').open('wb') as err:
    child = subprocess.Popen([sys._base_executable, '-I', '-B', '-c', code], cwd=root,
                             stdout=out, stderr=err, creationflags=subprocess.CREATE_NO_WINDOW)
    try:
        deadline = time.monotonic()+10
        while not (root/'marker.json').is_file() and time.monotonic() < deadline:
            time.sleep(.05)
        ids = json.loads((root/'marker.json').read_bytes())
        owned = [(pid, psutil.Process(pid).create_time()) for pid in ids]
        child.kill()  # own Popen handle, not a search by executable name
        child.wait(timeout=5)
        deadline = time.monotonic()+5
        def living():
            result=[]
            for pid,birth in owned:
                try:
                    p=psutil.Process(pid)
                    if p.create_time()==birth and p.is_running():result.append(p)
                except psutil.NoSuchProcess:pass
            return result
        while living() and time.monotonic() < deadline:
            time.sleep(.05)
        assert not living(), 'DEBUGGEES_SURVIVED_OBSERVER'
        result={'status':'PASS_DEBUGGER_EXIT_RETIRES_CHAIN','identities':owned}
        (root/'result.json').write_text(json.dumps(result,indent=2))
        print(json.dumps(result))
    finally:
        if child.poll() is None:
            child.kill()
            child.wait(timeout=5)
        for pid,birth in owned:
            try:
                p=psutil.Process(pid)
                if p.create_time()==birth and p.is_running():p.kill()
            except psutil.NoSuchProcess:pass
