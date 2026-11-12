from pathlib import Path
from fractions import Fraction as F
import collections,json,math,sys
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection,PolyCollection
sys.path.insert(0,str(Path(__file__).resolve().parent))
from deps import need,sha,dump

root=Path(sys.argv[1]);out=Path(sys.argv[2]);out.mkdir(exist_ok=False)
fig,axes=plt.subplots(2,2,figsize=(15,12),layout='constrained',gridspec_kw={'height_ratios':[1.35,1]});reports=[]
f=lambda x:float(F(*x))
for column,site in enumerate(('cont65','kit118')):
    product=root/(site+'-r0');value=json.loads((product/'assembly.json').read_bytes())
    available=sorted(product.glob('consumed-r*.json'));receipt=max(available,key=lambda p:int(p.stem.split('-r')[-1]));proof=json.loads(receipt.read_bytes())
    need(sha(product/'assembly.json')==proof['assembly_sha256'],'PRODUCT_PIN');edges=value['edges'];free=set(proof['free_in_all_frames']);ax,profile=axes[:,column]
    target_ids={t['id'] for t in value['targets']};models=json.loads(Path(value['inputs']['legacy/pilot-visible-surface-extraction-20261028/models.json']['path']).read_bytes())
    for m in models:
        if m['instance_id'] not in target_ids:continue
        name='legacy/pilot-visible-surface-extraction-20261028/'+m['file'];row=value['inputs'][name];p=Path(row['path']);need(sha(p)==row['sha256'],'MESH_PIN')
        with np.load(p,allow_pickle=False) as z:
            ax.add_collection(PolyCollection(z['bed'][:,:3][:,:,[0,2]],facecolors='#d6d8db',edgecolors='none'))
            ax.add_collection(PolyCollection(z['water'][:,:3][:,:,[0,2]],facecolors='#a4cde3',edgecolors='none'))
    segments=[np.asarray([e['a'],e['b']])[:,[0,2]] for e in edges]
    gaps=[max(f(v) for g in e['grid'] for v in g['b_minus_h']) for e in edges]
    lc=LineCollection(segments,cmap='coolwarm',norm=plt.Normalize(-.15,.15),linewidths=1.5);lc.set_array(np.array(gaps));ax.add_collection(lc)
    for e in edges:
        for pr in e['probes']:
            target=[f(x) for x in pr['target']];ax.scatter([target[0]],[target[2]],s=24,color='#087b37' if pr['id'] in free else '#222222',zorder=4)
    points=np.concatenate(segments);ax.set_xlim(points[:,0].min()-5,points[:,0].max()+5);ax.set_ylim(points[:,1].min()-5,points[:,1].max()+5);ax.set_aspect('equal');ax.grid(alpha=.15)
    ax.set_xlabel('X SOURCE (m)');ax.set_ylabel('Z SOURCE (m)');ax.ticklabel_format(useOffset=False)
    ax.set_title(f'{site}: {proof["pieces"]} piezas / {len(edges)} aristas exteriores\n{proof["positive_edges"]} aristas positivas · {len(free)}/{proof["probes"]} testigos libres en 4 hipótesis')
    fig.colorbar(lc,ax=ax,label='Máximo B−H en la arista (m)',shrink=.6)
    adjacent=collections.defaultdict(list)
    for i,e in enumerate(edges):
        for key in ('a','b'):adjacent[tuple(e[key])].append(i)
    need(all(len(v)==2 for v in adjacent.values()),'BOUNDARY_VERTEX_DEGREE');used=set();distance=0;loops=0
    while len(used)<len(edges):
        start=min(p for p,ids in adjacent.items() if any(i not in used for i in ids));current=start;loops+=1
        while True:
            options=[i for i in adjacent[current] if i not in used]
            if not options:need(current==start,'OPEN_BOUNDARY');break
            i=min(options);used.add(i);e=edges[i];reverse=tuple(e['b'])==current;length=math.dist(e['a'],e['b'])
            for g in reversed(e['grid']) if reverse else e['grid']:
                ts=list(map(f,g['t']));gap=list(map(f,g['b_minus_h']))
                if reverse:ts=[1-ts[1],1-ts[0]];gap=gap[::-1]
                profile.plot([distance+t*length for t in ts],gap,color='#b56522' if e['category'].startswith('CAP') else '#354558',lw=1)
            for pr in e['probes']:
                t=f(pr['t']);profile.scatter([distance+(1-t if reverse else t)*length],[f(pr['target_above_source_terrain'])],s=18,color='#087b37' if pr['id'] in free else '#222222',zorder=4)
            distance+=length;current=tuple(e['a'] if reverse else e['b'])
    profile.axhline(0,color='black',lw=.7);profile.grid(alpha=.2);profile.set_xlabel('Distancia sobre perímetro3D (m)');profile.set_ylabel('B−H SOURCE (m)')
    profile.set_title(f'Perfiles continuos · {loops} contorno cerrado\nMáximo {proof["max_b_minus_h"]*100:.3f} cm · naranja: caps')
    reports.append({'site':site,'assembly_sha256':sha(product/'assembly.json'),'consumer_sha256':sha(receipt),'boundary_edges':len(used),'loops':loops,'length_3d_m':distance})
fig.suptitle('Contornos completos de lechos · cont65 y kit118',fontsize=18)
fig.supxlabel('Azul claro: proyección del agua Visual. Verde: testigo interior libre en las4hipótesis; negro: bloqueado/inconcluso en alguna.\nPerfiles y segmentos SOURCE; no render humano, volumen de agua ni aceptación del mapa.',fontsize=10)
for suffix in ('png','svg'):fig.savefig(out/('assemblies-context.'+suffix),dpi=150)
plt.close(fig)
dump(out/'receipt.json',{'status':'ASSEMBLIES_CONTEXT_RENDERED','sites':reports,'images':[{'path':str(p),'bytes':p.stat().st_size,'sha256':sha(p)} for p in sorted(out.glob('assemblies-context.*'))]})
print(json.dumps(reports))
