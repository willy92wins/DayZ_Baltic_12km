from conservar51 import *
import ast
def depend():
 todo=[p.stem for p in (R/'fuentes').glob('*.py')]
 seen=set();added=[]
 while todo:
  n=todo.pop()
  if n in seen:continue
  seen.add(n)
  f=D/(n+'.py')
  if not f.exists():continue
  t=R/'fuentes'/f.name
  if not t.exists():added.append(n)
  copy(f,t)
  for q in ast.walk(ast.parse(f.read_bytes())):
   keys=[q.module] if isinstance(q,ast.ImportFrom) else ([v.name for v in q.names]if isinstance(q,ast.Import)else [])
   for name in keys:
    if name and (D/(name+'.py')).exists() and name not in seen:todo.append(name)
 print('Fuentes',len(seen),'adicionales',added)
if __name__=='__main__':depend()
