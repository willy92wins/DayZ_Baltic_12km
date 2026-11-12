"""SOURCE before/after, not a game capture or a physical acceptance image."""
from pathlib import Path
from fractions import Fraction as F
import json,sys
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from domain import ASSEMBLY,PRODUCTS,sha,pin,dump,need
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection

def perimeter(edges):
    adjacent={};byid={e['id']:e for e in edges}
    for e in edges:
        for key in ('a','b'):adjacent.setdefault(tuple(e[key]),[]).append(e['id'])
    need(all(len(v)==2 for v in adjacent.values()),'PERIMETER_DEGREE')
    start=min(adjacent);at=start;used=set();result=[]
    while len(used)<len(edges):
        choices=sorted(set(adjacent[at])-used);need(choices,'BROKEN_PERIMETER');e=byid[choices[0]]
        reverse=tuple(e['b'])==at;target=tuple(e['a'] if reverse else e['b'])
        result.append((e,reverse));used.add(e['id']);at=target
    need(at==start,'OPEN_PERIMETER');return result

def run(root,receipt,out):
    root,receipt,out=Path(root),Path(receipt),Path(out);out.mkdir(exist_ok=False)
    value=json.loads((root/'candidate.json').read_bytes());proof=json.loads(receipt.read_bytes())
    need(proof['status']=='BED_BOUNDARY_CORRECTION_MLOD_VERIFIED' and proof['candidate_sha256']==sha(root/'candidate.json'),'RECEIPT')
    pins=[pin(root/'candidate.json'),pin(receipt)];fig,axes=plt.subplots(2,2,figsize=(13,9),gridspec_kw={'height_ratios':[1.6,1]},layout='constrained')
    moves={tuple(r['before']):r for r in value['moves']}
    for column,site in enumerate(('cont65','kit118')):
        path=ASSEMBLY/(site+'-r0')/'assembly.json';need(sha(path)==PRODUCTS[site][0],'ASSEMBLY_PIN');pins.append(pin(path));old=json.loads(path.read_bytes())
        line=axes[1,column];plan=axes[0,column];new={r['id']:r for r in proof['sites'][site]['profiles']};offset=0.;lengths=[]
        for edge,reverse in perimeter(old['edges']):
            a=np.asarray(edge['a']);b=np.asarray(edge['b']);length=float(np.linalg.norm(b-a));lengths.append(length)
            plan.plot([a[0],b[0]],[a[2],b[2]],color='#a4adb8',lw=.8)
            for grid,color in ((edge['grid'],'#b54532'),(new[edge['id']]['grid'],'#187e58')):
                for part in grid:
                    t=[float(F(*v)) for v in part['t']];y=[100*float(F(*v)) for v in part['b_minus_h']]
                    if reverse:t=[1-v for v in t]
                    line.plot([offset+v*length for v in t],y,color=color,lw=1.15)
            offset+=length
        points=np.array([r['before'] for q,r in moves.items() if q in {tuple(e[k]) for e in old['edges'] for k in ('a','b')}])
        plan.scatter(points[:,0],points[:,2],c='#b54532',s=23,zorder=3,label='Vértice modificado (XZ fijo)')
        plan.set_aspect('equal');plan.set_xlabel('X SOURCE (m)');plan.set_ylabel('Z SOURCE (m)');plan.ticklabel_format(useOffset=False)
        plan.set_title(site+' · '+str(len(points))+' vértices');plan.grid(alpha=.18);plan.legend(fontsize=8)
        line.axhline(0,color='#444',lw=.7);line.axhline(-3,color='#777',lw=.7,ls=':')
        line.set_title('Perímetro completo · '+str(len(old['edges']))+' aristas');line.set_xlabel('Distancia por perímetro original (m)');line.set_ylabel('Lecho − terreno (cm)');line.grid(alpha=.18)
        line.plot([],[],color='#b54532',label='Original');line.plot([],[],color='#187e58',label='Candidato');line.legend(fontsize=8)
    fig.suptitle('Baltic · corrección del borde en SOURCE\n26 vértices / 8 MLOD; agua, terreno, XZ y juntas conservados',fontsize=14)
    fig.supxlabel('15 aristas objetivo ≤ −3 cm; todas las exteriores ≤ 0. Sin aceptación visual nativa, física o humana.',fontsize=10)
    outputs=[]
    for suffix in ('png','svg'):
        path=out/('boundary-before-after.'+suffix);fig.savefig(path,dpi=160);outputs.append(pin(path))
    plt.close(fig)
    for r in pins:need(sha(r['path'])==r['sha256'],'RENDER_INPUT_CHANGED')
    dump(out/'manifest.json',{'status':'SOURCE_BEFORE_AFTER_FIGURE','inputs':pins,'outputs':outputs})
    print(json.dumps({'status':'SOURCE_BEFORE_AFTER_FIGURE','outputs':outputs}))
if __name__=='__main__':run(*sys.argv[1:])
