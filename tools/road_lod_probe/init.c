// Read native Roadway vertices; never change roads or infer physical support.
class BLSpec
{
	string m_Shape;
	ref array<int> m_Indices;
};
class BLInput
{
	string m_Nonce;
	string m_World;
	ref array<ref BLSpec> m_Objects;
};
class BLPoint
{
	int m_Index;
	ref array<float> m_Local;
	ref array<float> m_World;
	ref array<float> m_GameWorld;
};
class BLObject
{
	string m_Shape;
	int m_NativeID;
	int m_RoadwayIndex = -1;
	ref array<string> m_LodNames = new array<string>;
	ref array<float> m_Transform = new array<float>;
	ref array<float> m_BoundingCenter;
	ref array<ref BLPoint> m_Points = new array<ref BLPoint>;
};
class BLReport
{
	string m_Status;
	string m_Error;
	string m_Nonce;
	string m_World;
	float m_Started;
	float m_Finished;
	float m_BankRadius = 250;
	ref array<float> m_BankCentre = {200, 100, 300};
	ref array<string> m_BankShapes = new array<string>;
	ref array<ref array<float>> m_Players = new array<ref array<float>>;
	ref array<ref BLObject> m_Objects = new array<ref BLObject>;
};

void main() {}

class BalticLodMission : MissionServer
{
	ref BLInput m_BLInput;
	ref BLReport m_BLReport;
	ref array<Man> m_BLPlayers = new array<Man>;
	float m_BLStable;
	bool m_BLDone;

	array<float> BLArray(vector value)
	{
		array<float> result = new array<float>;
		result.Insert(value[0]); result.Insert(value[1]); result.Insert(value[2]);
		return result;
	}

	string BLShape(Object obj)
	{
		string name = obj.GetShapeName();
		name.Replace("\\", "/"); name.ToLower();
		return name;
	}

	void BLSave(string status, string error)
	{
		string writeError;
		m_BLReport.m_Status = status;
		m_BLReport.m_Error = error;
		m_BLReport.m_Finished = GetGame().GetTime();
		if (m_BLReport.m_Nonce == "")
		{
			Print("BALTIC_LOD_INPUT_FAILED " + error);
			return;
		}
		if (!JsonFileLoader<BLReport>.SaveFile("$profile:baltic-lod-" + m_BLReport.m_Nonce + ".json", m_BLReport, writeError))
			Print("BALTIC_LOD_WRITE_FAILED " + writeError);
	}

	void BLCapture()
	{
		string error;
		string name;
		array<Object> found = new array<Object>;
		array<Object> bank = new array<Object>;
		array<CargoBase> cargos = new array<CargoBase>;
		array<LOD> lods = new array<LOD>;
		Object obj;
		Object target;
		LOD roadway;
		BLObject row;
		BLPoint point;
		BLSpec spec;
		vector matrix[4];
		vector modelPoint;
		int i; int j; int k; int matches; int lodMatches; int vertexIndex;
		m_BLInput = new BLInput;
		m_BLReport = new BLReport;
		m_BLReport.m_Started = GetGame().GetTime();
		if (!JsonFileLoader<BLInput>.LoadFile("$mission:lod-input.json", m_BLInput, error))
		{
			BLSave("INCONCLUSIVE", error); return;
		}
		if (!m_BLInput) { BLSave("INCONCLUSIVE", "INPUT_NULL"); return; }
		m_BLReport.m_Nonce = m_BLInput.m_Nonce;
		m_BLReport.m_World = GetGame().GetWorldName();
		BLSave("STARTED", "");
		if (!m_BLInput.m_Objects || m_BLInput.m_World != m_BLReport.m_World || m_BLInput.m_Objects.Count() != 3)
		{
			BLSave("INCONCLUSIVE", "INPUT_SCOPE"); return;
		}
		for (i = 0; i < m_BLPlayers.Count(); i++)
			m_BLReport.m_Players.Insert(BLArray(m_BLPlayers[i].GetPosition()));
		GetGame().GetObjectsAtPosition3D("200 100 300", 250, found, cargos);
		if (found.Count() > 1024 || cargos.Count() > 0)
		{
			BLSave("INCONCLUSIVE", "INVENTORY_CAP"); return;
		}
		for (i = 0; i < found.Count(); i++)
		{
			obj = found[i];
			if (obj && bank.Find(obj) == -1)
			{
				bank.Insert(obj); m_BLReport.m_BankShapes.Insert(BLShape(obj));
			}
		}
		for (i = 0; i < 3; i++)
		{
			spec = m_BLInput.m_Objects[i]; target = null; matches = 0;
			if (!spec || !spec.m_Indices) { BLSave("INCONCLUSIVE", "SPEC_NULL"); return; }
			for (j = 0; j < bank.Count(); j++)
			{
				if (BLShape(bank[j]) == spec.m_Shape) { target = bank[j]; matches++; }
			}
			if (matches != 1 || spec.m_Indices.Count() < 1 || spec.m_Indices.Count() > 256)
			{
				BLSave("INCONCLUSIVE", "TARGET_OR_INDEX_SCOPE " + spec.m_Shape); return;
			}
			row = new BLObject; row.m_Shape = BLShape(target); row.m_NativeID = target.GetID();
			target.GetTransform(matrix);
			for (j = 0; j < 4; j++)
				for (k = 0; k < 3; k++) row.m_Transform.Insert(matrix[j][k]);
			row.m_BoundingCenter = BLArray(target.GetBoundingCenter());
			m_BLReport.m_Objects.Insert(row);
			lods.Clear(); roadway = null; lodMatches = 0;
			if (!target.GetLODS(lods) || lods.Count() > 32)
			{
				BLSave("INCONCLUSIVE", "LOD_LIST " + spec.m_Shape); return;
			}
			for (j = 0; j < lods.Count(); j++)
			{
				name = target.GetLODName(lods[j]); name.ToLower(); row.m_LodNames.Insert(name);
				if (name == LOD.NAME_ROADWAY) { roadway = lods[j]; lodMatches++; row.m_RoadwayIndex = j; }
			}
			if (lodMatches != 1 || !roadway)
			{
				BLSave("INCONCLUSIVE", "ROADWAY_LOD_NOT_UNIQUE " + spec.m_Shape); return;
			}
			for (j = 0; j < spec.m_Indices.Count(); j++)
			{
				vertexIndex = spec.m_Indices[j];
				if (vertexIndex < 0 || vertexIndex >= 256 || GetGame().GetTime() - m_BLReport.m_Started > 60000)
				{
					BLSave("INCONCLUSIVE", "INDEX_OR_DEADLINE"); return;
				}
				modelPoint = roadway.GetVertexPosition(vertexIndex);
				point = new BLPoint; point.m_Index = vertexIndex;
				point.m_Local = BLArray(modelPoint);
				point.m_World = BLArray(target.ModelToWorld(modelPoint));
				point.m_GameWorld = BLArray(GetGame().ObjectModelToWorld(target, modelPoint));
				row.m_Points.Insert(point);
			}
		}
		BLSave("CAPTURED", "");
	}

	override PlayerBase CreateCharacter(PlayerIdentity identity, vector pos, ParamsReadContext ctx, string characterName)
	{
		pos = "200 0 300"; pos[1] = GetGame().SurfaceY(pos[0], pos[2]) + 0.2;
		return super.CreateCharacter(identity, pos, ctx, characterName);
	}

	override void OnUpdate(float timeslice)
	{
		super.OnUpdate(timeslice);
		if (m_BLDone) return;
		m_BLPlayers.Clear(); GetGame().GetPlayers(m_BLPlayers);
		if (m_BLPlayers.Count() == 0) { m_BLStable = 0; return; }
		if (vector.Distance(m_BLPlayers[0].GetPosition(), "200 3 300") > 100) { m_BLStable = 0; return; }
		m_BLStable += timeslice;
		if (m_BLStable >= 10) { m_BLDone = true; BLCapture(); }
	}
};

Mission CreateCustomMission(string path) { return new BalticLodMission(); }
