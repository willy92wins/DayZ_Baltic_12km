"""Independent direct array lookup for each saved selector and both neighbours."""
from pathlib import Path
from collections import Counter
import importlib.util, json, math, sys, time
import numpy as np

spec=importlib.util.spec_from_file_location('edge_io',Path(__file__).with_name('bind.py'))
io=importlib.util.module_from_spec(spec);spec.loader.exec_module(io)

def validate(xy,edges,chains,saved,doc):
    need=io.need
    need(doc['schema']=='baltic-q05-edge-bindings-v1' and doc['status']=='PRODUCED_NOT_CONSUMED','DOCUMENT')
    need(doc['limits']==io.LIMITS,'LIMITS')
    need(doc['universe']=={'nodes':len(xy),'edges':len(edges),'chains':len(chains)},'UNIVERSE')
    need(np.isfinite(xy).all() and np.isfinite(edges).all(),'FINITE')
    need(np.equal(edges[:,:2],np.floor(edges[:,:2])).all(),'IDS')
    ids=edges[:,:2].astype(int)
    need((ids>=0).all() and (ids<len(xy)).all(),'RANGE')
    actual=Counter(tuple(sorted(row)) for row in ids.tolist())
    expected=Counter(tuple(sorted((a,b))) for c in chains for a,b in zip(c,c[1:]))
    need(actual==expected and all(n==1 for n in actual.values()),'COVERAGE')
    lengths=np.sqrt(np.sum((xy[ids[:,1]]-xy[ids[:,0]])**2,axis=1))
    need((lengths>0).all() and (np.abs(lengths-edges[:,2])<=1e-9).all(),'LENGTHS')
    need(len(doc['rows'])==len(saved),'ROW_COUNT')
    selectors=[(x['chain_index'],x['edge_ordinal_in_chain']) for x in doc['rows']]
    need(len(set(selectors))==len(selectors),'DUPLICATE')
    for old,row in zip(saved,doc['rows']):
        need(set(row)==set(old)|{'global_nodes','xy','neighbors'},'FIELDS')
        need(all(row[k]==v for k,v in old.items() if k!='global_edge_index'),'SAVED_FIELDS')
        ci,oi=old['chain_index'],old['edge_ordinal_in_chain'];chain=chains[ci]
        need(old['nodes']==chain[oi:oi+2],'SELECTOR')
        need(old['flattened_road_row_index']==sum(len(c)-1 for c in chains[:ci])+oi,'FLAT')
        station=math.fsum(math.hypot(*(xy[b]-xy[a])) for a,b in zip(chain[:oi],chain[1:oi+1]))
        need(abs(station-old['station_m'])<=1e-9,'STATION')
        need(len(row['neighbors'])==2,'NEIGHBORS')
        checks=[(row,old['nodes'])]
        for n,side,nodes in zip(row['neighbors'],['previous','next'],[chain[oi-1:oi+1],chain[oi+1:oi+3]]):
            need(set(n)=={'side','nodes','global_edge_index','global_nodes','xy','length_m'} and n['side']==side,'NEIGHBOR_FIELDS')
            need(nodes==old[side+'_nodes'],'SAVED_NEIGHBOR');checks.append((n,nodes))
        for bound,nodes in checks:
            # Direct native-array scan; deliberately does not call the producer lookup/graph.
            a,b=nodes
            matches=np.flatnonzero(((ids[:,0]==a)&(ids[:,1]==b))|((ids[:,0]==b)&(ids[:,1]==a)))
            need(len(matches)==1 and type(bound['global_edge_index']) is int and bound['global_edge_index']==int(matches[0]),'GLOBAL_INDEX')
            index=int(matches[0])
            need(bound['nodes']==nodes and bound['global_nodes']==ids[index].tolist(),'NODE_BINDING')
            need(bound['xy']==xy[nodes].tolist(),'XY')
            need(type(bound['length_m']) in (int,float) and math.isfinite(bound['length_m']) and abs(bound['length_m']-lengths[index])<=1e-9,'BOUND_LENGTH')
    return {'status':'EXACT_EDGE_BINDINGS_VERIFIED','rows':len(saved),'neighbor_bindings':2*len(saved),
            'universe':doc['universe'],'limits':io.LIMITS}

def main(out):
    started=time.monotonic();raw,xy,edges,chains,saved=io.sources()
    for name,data in raw.items():io.need((out/'source-backup'/name).read_bytes()==data,'BACKUP')
    doc=json.loads((out/'bindings.json').read_bytes())
    result=validate(xy,edges,chains,saved,doc)
    for pin in io.PINS.values():io.read_exact(*pin)
    result['seconds']=time.monotonic()-started;io.dump(out/'consumed.json',result);print(json.dumps(result))

if __name__=='__main__':main(Path(sys.argv[1]))
