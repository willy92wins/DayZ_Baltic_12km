"""Pinned read-only helpers extracted from C1C2A; no historical CLI import."""

from pathlib import Path

import hashlib,json,os,stat,time

class Stop(Exception):pass

def need(ok,code):
    if not ok:raise Stop(code)

def ident(s):return [s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns]

def guard(p):
    for q in [Path(p),*Path(p).parents]:
        s=q.lstat();need(not stat.S_ISLNK(s.st_mode) and not getattr(s,'st_file_attributes',0)&1024,'REPARSE')

def read_hash(p,cap=67108864,deadline=float('inf'),copy=None,collect=False):
    need(copy is None,'READ_ONLY')
    p=Path(p);guard(p);pre=ident(p.stat());need(stat.S_ISREG(p.stat().st_mode),'FILE_TYPE');need(pre[2]<=cap,'CAP')
    digest=hashlib.sha256();n=0;chunks=[];out=None
    try:
        with p.open('rb') as f:
            need(ident(os.fstat(f.fileno()))==pre,'IDENTITY')
            while True:
                need(time.monotonic()<deadline,'BUDGET');b=f.read(min(1048576,cap-n+1))
                if not b:break
                n+=len(b);need(n<=cap,'CAP');digest.update(b)
                if collect:chunks.append(b)
            need(ident(os.fstat(f.fileno()))==pre,'IDENTITY')
        guard(p);need(ident(p.stat())==pre and n==pre[2],'IDENTITY')
    finally:
        pass
    row={'bytes':n,'sha256':digest.hexdigest(),'identity':pre}
    return (row,b''.join(chunks)) if collect else row

def pincheck(row,deadline=float('inf')):
    got=read_hash(row['path'],max(row['bytes'],1),deadline);need((got['bytes'],got['sha256'])==(row['bytes'],row['sha256']),'PIN')
    if 'identity' in row:need(got['identity']==row['identity'],'IDENTITY')
    return got

def load(p,pin,deadline=float('inf')):
    row,b=read_hash(p,33554432,deadline,collect=True);need(row['sha256']==pin,'PIN');return json.loads(b)

def relative(value):
    need(isinstance(value,str) and value and '\\' not in value and ':' not in value and all(x not in ('','.','..') for x in value.split('/')) and all(32<=ord(x)<127 for x in value),'PATH')
    return value

def dirs_for(files):return {p.as_posix() for x in files for p in Path(x).parents if str(p)!='.'}

def inventory(root,allowed,until):
    root=Path(root);guard(root);files=set();dirs=set();count=0
    for folder,sub,names in os.walk(root,followlinks=False):
        for name in sub+names:
            need(time.monotonic()<until,'BUDGET');p=Path(folder)/name;guard(p);count+=1;need(count<=32768,'CAP');rel=p.relative_to(root).as_posix()
            if p.is_dir():dirs.add(rel)
            elif p.is_file():files.add(rel)
            else:raise Stop('FILE_TYPE')
    need(files==set(allowed) and dirs==dirs_for(allowed),'INVENTORY')
    return files

def scan(root,expected,until,previous=None):
    inventory(root,expected,until);rows={}
    for name,pin in expected.items():
        row=read_hash(Path(root)/name,134217728 if name.lower().endswith('.wrp') else 67108864,until)
        need((row['bytes'],row['sha256'])==(pin['bytes'],pin['sha256']),'PIN')
        if previous is not None:need(row==previous[name],'IDENTITY')
        rows[name]=row
    return rows

def canonical(c,until):
    spec=c['canonical_preflight'];alias=spec['alias'];p=Path(alias['path'])
    def aliascheck():
        s=p.lstat();need((s.st_dev,s.st_ino,getattr(s,'st_reparse_tag',0),os.readlink(p))==(alias['dev'],alias['ino'],alias['tag'],alias['target']),'ALIAS_CHANGED');need(p.resolve(strict=True)==Path(spec['file']['path']).parent,'ALIAS_CHANGED')
    def ancestors():
        for row in spec['ancestors']:
            q=Path(row['path']);guard(q);s=q.lstat();need((s.st_dev,s.st_ino,q.is_dir())==(row['dev'],row['ino'],row['is_dir']),'IDENTITY')
    aliascheck();ancestors();pincheck(spec['file'],until);ancestors();aliascheck()

def profile(c,until):
    rows=[];count=0;total=0
    for base in map(Path,c['profile_roots']):
        if not base.exists():continue
        guard(base)
        for app in base.glob('AddonBuilder*'):
            pending=[app]
            while pending:
                p=pending.pop();guard(p);count+=1;need(count<=256,'CAP');need(time.monotonic()<until,'BUDGET')
                if p.is_dir():pending.extend(p.iterdir())
                elif p.name=='user.config':
                    row=read_hash(p,4194304,until);total+=row['bytes'];need(total<=16777216,'CAP');rows.append({'path':str(p),**row})
    return sorted(rows,key=lambda r:r['path'])

def mappings(c,until):
    old=load(c['c1b']['path'],c['c1b']['sha256'],until);arms={}
    for arm in ['control','candidate']:
        items=[r for r in old['files'] if r['scope'] in ('common',arm)];table={relative(r['dest']):{'bytes':r['bytes'],'sha256':r['sha256']} for r in items}
        need(len(table)==len(items),'PATH');need(len({x.lower() for x in table})==len(table),'PATH');arms[arm]=table
    fixed={}
    for r in c['tool_files']:fixed['tools/AddonBuilder/'+relative(r['dest'])]=r
    for key,dest in c['fixed_destinations'].items():need(dest in ['fixed/include.lst','fixed/exclude.lst','fixed/preflight-local.py'],'PATH');fixed[dest]=c[key]
    need(len(fixed)==len(c['tool_files'])+3,'PATH');return arms,fixed

def inputs(c,until):
    canonical(c,until);rows={}
    for row in [c['c1b'],c['c1b_consumer'],*c['tool_files'],*c['tools'].values(),c['include'],c['exclude'],c['preflight'],c['preflight_original'],c['os_helper'],*c['evidence']]:rows[row['path']]=pincheck(row,until)
    return rows
