from pathlib import Path
import os
for path in ('E:/DayZ-Baltic-Archive','E:/DayZ-Baltic-Archive/entregas','E:/DayZ-Baltic-Archive/entregas/2026-12-19','E:/codex-tmp'):
 p=Path(path)
 if not(p.is_dir()and p.resolve()==p and not p.is_junction()and not p.is_symlink()):raise ValueError(path)
 with os.scandir(path)as it:
  names=[entry.name for entry in it if 'codex-tmp'not in path or any(tag in entry.name.lower()for tag in ('baltic','narva','begunit','ustlug','ust-lug','moskovski','balti','zhelcha','pliussa','suyda'))]
 print(p.name,len(names),', '.join(names)[:740],flush=True)
