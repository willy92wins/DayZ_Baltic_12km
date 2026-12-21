"""Compare against a supplied original AL01 kit, without changing either archive."""
import io,json,hashlib,sys
from pathlib import Path
from zipfile import ZipFile
from check import readbank,ODOL,R,NAME
from topology import py3d
def hashdata(data):return hashlib.sha256(data).hexdigest()
def compare(original):
    with ZipFile(original) as bank:
        mlod=bank.read('Fuente/'+NAME+'/'+NAME+'.p3d')
        pbo=bank.read('@'+NAME+'/Addons/'+NAME+'.pbo')
        ref=bank.read('Referencias/AL01.png')
        baseline=json.loads(bank.read('qa/verificacion.json'))
    assert ref==(R/'Referencias/AL01.png').read_bytes()
    newmlod=(R/'Fuente'/NAME/(NAME+'.p3d')).read_bytes()
    def physical_mlod(buf):
        signatures={}
        for lod in py3d.P3D(io.BytesIO(buf)).lods:
            if lod.resolution<10000:continue
            mem=io.BytesIO();lod.write(mem)
            signatures[str(lod.resolution)]=hashdata(mem.getvalue())
        return signatures
    old=physical_mlod(mlod);new=physical_mlod(newmlod);assert old==new,(old,new)
    def shapes(raw):
        entries=readbank(raw)[1];model=ODOL.from_bytes(entries[NAME+'.p3d'],strict=True)
        result={}
        for lod in model.lods:
            if lod.resolution<10000:continue
            shape={'vertices':[(p.x,p.y,p.z) for p in lod.vertices],
                   'faces':[list(f.vertex_indices) for f in lod.faces],
                   'properties':dict(lod.named_properties)}
            result[str(lod.resolution)]=hashdata(json.dumps(shape,sort_keys=True).encode('utf-8'))
        return result
    compiled=shapes(pbo);newpbo=(R/('@'+NAME)/'Addons'/(NAME+'.pbo')).read_bytes()
    assert compiled==shapes(newpbo)
    assert not any(n.lower().endswith('.paa') for n in readbank(newpbo)[1])
    revised=json.loads((R/'qa/verificacion.json').read_text('utf8'))
    for key in ('bounds','entradas','apoyos','limites_pasillo','camaras','altura_sobre_terreno_m','shadow_source_only'):
        assert baseline[key]==revised[key],key
    assert all(t.lower().startswith('dz') and t.lower().endswith('_co.paa') for t in revised['materiales'] if t)
    report={'referencia_sha256':hashdata(ref),'mlod_sombra_y_fisica_sha256':new,'odol_vertices_indices_y_propiedades_sha256':compiled,'PAA_incluidos':0,'PBO_anterior':hashdata(pbo),'PBO_revisado':hashdata(newpbo)}
    (R/'qa/paridad.json').write_text(json.dumps(report,indent=2),'utf8')
    print(json.dumps(report))
if __name__=='__main__':compare(sys.argv[1])