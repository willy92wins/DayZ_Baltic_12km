"""Generate the new mission as an asserted delta over the sealed Q11 source."""
from pathlib import Path
import hashlib

HERE = Path(__file__).resolve().parent
OLD = HERE.parent / 'q11_native_slopes/init.c'
EXPECTED = '4ff455e66c23e54217df2c416ff6517e4111ed276cd1733b409689b2f0862add'


def source():
    raw = OLD.read_bytes()
    if hashlib.sha256(raw).hexdigest() != EXPECTED:
        raise ValueError('MISSION_BASE_CHANGED')
    text = raw.decode('utf-8').replace('\r\n','\n')
    replacements = [
        ('BalticQ11SlopesMission', 'BalticQ11BodyMission', 2),
        ('baltic-q11-', 'baltic-q11-body-', 2),
        ('BALTIC_Q11_', 'BALTIC_Q11_BODY_', 6),
        ('q11-input.json', 'q11-body-input.json', 1),
        ('m_QInput.m_Probes.Count() != 112', 'm_QInput.m_Probes.Count() != 1568', 1),
        ('m_QProbeIndex != 112', 'm_QProbeIndex != 1568', 1),
        ('now - m_QReport.m_Started > 60000', 'now - m_QReport.m_Started > 300000', 1),
        ('    float m_TerrainY;', '''    float m_TerrainY;
    float m_QueryY;
    float m_RoadY;
    float m_SurfaceY3D;
    string m_SurfaceType;
    bool m_IsPond;
    bool m_IsSea;
    float m_WaterDepth;
    float m_WaterNoWave;
    float m_WaterWave;''', 1),
        ('        row.m_TerrainY = GetGame().SurfaceY(spec.m_X, spec.m_Z);', '''        row.m_TerrainY = GetGame().SurfaceY(spec.m_X, spec.m_Z);
        row.m_QueryY = spec.m_Y + 1.0;
        row.m_RoadY = GetGame().SurfaceRoadY3D(spec.m_X, row.m_QueryY, spec.m_Z, RoadSurfaceDetection.UNDER);
        string surface;
        row.m_SurfaceY3D = GetGame().SurfaceGetType3D(spec.m_X, row.m_QueryY, spec.m_Z, surface);
        row.m_SurfaceType = surface;
        row.m_IsPond = GetGame().SurfaceIsPond(spec.m_X, spec.m_Z);
        row.m_IsSea = GetGame().SurfaceIsSea(spec.m_X, spec.m_Z);
        vector query = Vector(spec.m_X, spec.m_Y, spec.m_Z);
        row.m_WaterDepth = GetGame().GetWaterDepth(query);
        row.m_WaterNoWave = GetGame().GetWaterSurfaceHeightNoFakeWave(query);
        row.m_WaterWave = GetGame().GetWaterSurfaceHeightWithFakeWave(query);''', 1),
    ]
    for old, new, count in replacements:
        if text.count(old) != count:
            raise ValueError('DELTA_COUNT:' + old)
        text = text.replace(old, new)
    # Bounded batching removes the one-probe-per-tick dependency, not the deadline.
    begin=text.index('        QProbe();',text.index('    override void OnUpdate'))
    end=text.index('        QSave("CAPTURED", "");',begin)+len('        QSave("CAPTURED", "");')
    block=text[begin:end]
    text=text[:begin]+'        int batch;\n        for (batch = 0; batch < 16; batch++)\n        {\n'+''.join('    '+line+'\n' for line in block.splitlines()).replace('                return;\n            }\n            if (m_QProbePass == 0)','                continue;\n            }\n            if (m_QProbePass == 0)')+'            return;\n        }'+text[end:]
    return text


if __name__ == '__main__':
    result = source()
    with (HERE / 'init.c').open('x', encoding='utf-8', newline='\n') as f:
        f.write(result)
    print('NEW_BODY_MISSION_SOURCE_WRITTEN')
