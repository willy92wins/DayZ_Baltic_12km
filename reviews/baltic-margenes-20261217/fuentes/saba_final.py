"""Cotejo local de las vistas Y contra la entrega Z, sin usar directorios de trabajo."""
from revision17 import read,code,sha,pbo_table,O,R,w
import sys,time,zipfile,json
import numpy as np
sys.path.insert(0,str(O.parent/'work/ferrocarril/lector'))
import odol_reader as od
import verify_luga_native as vv

def entrega():
    final=read(O/'Baltic-Margenes.json')
    assert final['mapa']=='e897ce4913703aec4976c21aa0d39ba99d5d3e3836c1ac8c957bc47320f25c81'
    fases={}
    for v in final['visitas'][-2:]:
        letra=v['letra']
        k=R/('visita'+letra)
        cert=R/'evidencia'/letra/'Baltic-Margenes.json'
        geo=read(k/'geo-views.json')
        assert sha(cert)==geo['source'] and geo['pin']==v['mini']
        u=read(cert)
        f=k/('short-views-'+v['mini'][:12])
        assert sha(f/'index.json')==v['indice']
        assert read(f/'installed.json')['addons']==read(f/'checked.json')['after']['addons']==u['archivos']==v['addons']
        assert u['mapa']==v['paquete'] and u['padre']==final['padre'] and u['mundo']==final['mundo']
        fases[letra]=u
    y,z=fases['Y'],fases['Z']
    assert z['archivos']==final['archivos'] and y['capas']==z['capas'] and y['mezcla']==z['mezcla']
    dif=[]
    for p0,t in y['pbo'].items():
        b=z['pbo'][p0]
        assert t['padre']==b['padre'] and not (t['nuevos'] or b['nuevos'])
        assert t['ahora']==y['archivos'][p0] and b['ahora']==z['archivos'][p0]
        for n in sorted(set(t['modelos'])|set(b['modelos'])):
            aa=t['modelos'].get(n,b['antes'].get(n))
            bb=b['modelos'].get(n,t['antes'].get(n))
            assert aa and bb
            if aa!=bb:dif.append((p0,n,aa,bb))
    assert len(dif)==2 and {n for p,n,a,b in dif}=={'p31_9c380239c653e995.p3d','rl_16830688.p3d'}
    assert all(p=='baltic_water_v30.pbo' for p,n,a,b in dif)
    same=[p for p,h in y['archivos'].items()if z['archivos'][p]==h]
    assert set(same)=={'narva_trial.pbo','baltic_stream_pilot.pbo'}
    return y,z,same,dif

def avanzar(f,offset):
    while f.tell()<offset:
        b=f.read(min(1<<20,offset-f.tell()))
        assert b
    assert f.tell()==offset

def elemento(m,p,n,h):
    with zipfile.ZipFile(O/m['fichero'])as z:
        obj=z.getinfo('@BalticPondShore/Addons/'+p)
        with z.open(obj)as f:
            hd,tabla,attrs=pbo_table(f,obj.file_size)
            a=tabla[n]
            avanzar(f,a.offset)
            assert a.size<8<<20
            data=f.read(a.size)
            assert code(data)==h
            return data

def indice(header,total):
    r=vv.Reader(header,time.monotonic()+90.)
    r.pos=sum(map(len,vv.native_prefix(header)[0].values()))
    for _ in range(r.u32()):
        r.string()
        r.take('<B')
    ns=[r.string().decode('ascii').replace('\\','/').lower()for _ in range(r.u32())]
    uid=code(b''.join(n.encode('ascii')+b'\0'for n in sorted(ns)))
    assert vv.LARGE_MODEL_INVENTORIES.setdefault(len(ns),uid)==uid
    d=vv.world_sections(header,total)[0]
    assert d['count']==2584973 and d['names']==ns
    return ns,d['offset'],d['count']

def escena(m,dif):
    # Leer en bloques, conservando solo las instancias de los modelos que cambiaron.
    import hashlib
    with zipfile.ZipFile(O/m['fichero'])as z:
        obj=z.getinfo('@BalticPondShore/Addons/narva_trial.pbo')
        with z.open(obj)as f:
            hd,tabla,attrs=pbo_table(f,obj.file_size)
            a=tabla['baltic_trial.wrp']
            avanzar(f,a.offset)
            header=bytearray()
            for _ in range(32):
                header.extend(f.read(1<<20))
            digest=hashlib.sha256(header)
            ns,pos,count=indice(header,a.size)
            ids=[ns.index('baltic_water_v30/'+n)for _,n,_,_ in dif]
            assert pos<=len(header)
            tail=memoryview(header)[pos:]
            rows=[]
            for _ in range(0,count,8192):
                size=min(count,8192)*vv.DTYPE.itemsize
                if len(tail)>=size:
                    chunk=tail[:size]
                    tail=tail[size:]
                else:
                    nex=f.read(size-len(tail))
                    digest.update(nex)
                    chunk=bytes(tail)+nex
                    tail=b''
                assert len(chunk)==size
                arr=np.frombuffer(chunk,dtype=vv.DTYPE)
                keep=arr[np.isin(arr['model'],ids)]
                if len(keep):rows.append(keep.copy())
                count-=len(arr)
            assert not count and not len(tail)
            while f.tell()<a.offset+a.size:
                extra=f.read(min(1<<20,a.offset+a.size-f.tell()))
                assert extra
                digest.update(extra)
            assert digest.hexdigest()==m['mundo']
    return ns,np.concatenate(rows)

def medir():
    y,z,iguales,dif=entrega()
    ns,tab=escena(z,dif)
    fotos=read(R/'evidencia/Y/tomas.json')
    sectores={16819847:'Kureya',16830688:'Zhelcha'}
    result=[]
    for p,n,a,b in dif:
        model='baltic_water_v30/'+n
        lectura=od.ODOL.from_bytes(elemento(z,p,n,b),strict=True)
        assert not lectura.lod_errors
        raw=np.array([(v.x,v.y,v.z)for v in lectura.lods[0].vertices])
        assert np.isfinite(raw).all() and len(raw)
        inst=tab[tab['model']==ns.index(model)]
        assert len(inst)
        for obj in inst:
            i=int(obj['ids'])
            pose=obj['matrix'].reshape(4,3).astype(float)
            pts=(raw@pose[:3]+pose[3])[:,[0,2]]
            low=pts.min(axis=0)
            high=pts.max(axis=0)
            dist={}
            for key in ('SABA','SB','TN','ZGIRO'):
                f=fotos[key]
                assert f['package']==y['mapa'] and f['sha']==sha(O/'Baltic-Margenes-Fotos'/f['file'])
                c=np.array(f['feet'])[[0,2]]
                dist[key]=round(float(np.linalg.norm(c-np.clip(c,low,high))),2)
            result.append(dict(pieza=i,sector=sectores.get(i),modelo=model,sha_Y=a,sha_Z=b,min_XZ=low.tolist(),max_XZ=high.tolist(),metros_hasta_caja=dist))
    assert len(result)==2 and {d['pieza']for d in result}==set(sectores)
    assert min(d['metros_hasta_caja'][k] for d in result for k in ('SABA','SB'))>2500
    return dict(desde=y['mapa'],hasta=z['mapa'],wrp_identico=z['mundo'],pbo_identicos=iguales,capas_identicas=len(z['capas']),mascara_identica=True,entradas_distintas=result,
        alcance='Distancia horizontal al rectángulo de cada modelo final en el terreno. Las fotos son de Y. La medida no equivale a repetir las cámaras en Z.')

if __name__=='__main__':
    print(json.dumps(medir(),ensure_ascii=False,indent=2))
