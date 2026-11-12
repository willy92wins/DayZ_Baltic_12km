// Server-only probe of existing WRP objects. No object creation or map changes.
class BRSpec
{
	int m_RoadIndex;
	string m_Shape;
	ref array<float> m_Transform;
	ref array<int> m_Indices;
};
class BRInput
{
	string m_Nonce;
	string m_World;
	ref array<ref BRSpec> m_Objects;
};
class BRPoint
{
	int m_Index;
	ref array<float> m_Local;
	ref array<float> m_World;
	ref array<float> m_GameWorld;
};
class BRObject
{
	int m_RoadIndex;
	string m_Status;
	string m_Shape;
	int m_NativeID;
	int m_PlayerID;
	float m_MoveTime;
	float m_CaptureTime;
	int m_FoundCount;
	int m_CargoCount;
	int m_Matches;
	int m_RoadwayIndex = -1;
	ref array<float> m_Player;
	ref array<ref array<float>> m_CandidatePoses = new array<ref array<float>>;
	ref array<string> m_LodNames = new array<string>;
	ref array<float> m_Transform;
	ref array<float> m_BoundingCenter;
	ref array<string> m_PoseOrders = new array<string>;
	ref array<ref BRPoint> m_Points = new array<ref BRPoint>;
};
class BRReport
{
	string m_Status;
	string m_Error;
	string m_Nonce;
	string m_World;
	float m_Started;
	float m_Adopted;
	float m_Finished;
	float m_Radius = 100;
	ref array<ref BRObject> m_Objects = new array<ref BRObject>;
};

void main() {}

class BalticBridgeLodMission : MissionServer
{
	ref BRInput m_BRInput;
	ref BRReport m_BRReport = new BRReport;
	ref array<Man> m_BRPlayers = new array<Man>;
	ref array<Object> m_BRFound = new array<Object>;
	ref array<Object> m_BRUnique = new array<Object>;
	ref array<CargoBase> m_BRCargos = new array<CargoBase>;
	ref array<LOD> m_BRLods = new array<LOD>;
	Man m_BRPlayer;
	bool m_BRInitialized;
	bool m_BRMoving;
	bool m_BRDone;
	int m_BRIndex;
	float m_BRMoveTime;

	array<float> BRArray(vector value)
	{
		array<float> result = new array<float>;
		result.Insert(value[0]); result.Insert(value[1]); result.Insert(value[2]);
		return result;
	}
	array<float> BRMatrix(Object obj)
	{
		array<float> result = new array<float>;
		vector matrix[4];
		int i; int j;
		obj.GetTransform(matrix);
		for (i = 0; i < 4; i++)
			for (j = 0; j < 3; j++) result.Insert(matrix[i][j]);
		return result;
	}
	string BRShape(Object obj)
	{
		string value = obj.GetShapeName();
		value.Replace("\\", "/"); value.ToLower();
		return value;
	}
	bool BRPose(array<float> actual, array<float> expected, bool transpose)
	{
		int i; int expectedIndex; int rowIndex; int columnIndex; float tolerance; float delta;
		if (actual.Count() != 12 || expected.Count() != 12) return false;
		for (i = 0; i < 12; i++)
		{
			tolerance = 0.00001;
			if (i >= 9) tolerance = 0.03;
			expectedIndex = i;
			if (transpose && i < 9) { rowIndex = i / 3; columnIndex = i % 3; expectedIndex = columnIndex * 3 + rowIndex; }
			delta = actual[i] - expected[expectedIndex];
			if (delta != delta || delta > tolerance || delta < -tolerance) return false;
		}
		return true;
	}
	void BRSave(string status, string error)
	{
		string writeError;
		m_BRReport.m_Status = status; m_BRReport.m_Error = error;
		m_BRReport.m_Finished = GetGame().GetTime();
		if (m_BRReport.m_Nonce == "") { Print("BALTIC_BRIDGE_INPUT_FAILED " + error); return; }
		if (!JsonFileLoader<BRReport>.SaveFile("$profile:baltic-bridges-" + m_BRReport.m_Nonce + ".json", m_BRReport, writeError))
			Print("BALTIC_BRIDGE_WRITE_FAILED " + writeError);
	}
	void BRStop(string error)
	{
		m_BRDone = true; BRSave("INCONCLUSIVE", error);
	}
	void BRLoad()
	{
		string error; int i; int j; BRSpec spec;
		m_BRInitialized = true; m_BRReport.m_Started = GetGame().GetTime();
		m_BRInput = new BRInput;
		if (!JsonFileLoader<BRInput>.LoadFile("$mission:bridge-input.json", m_BRInput, error)) { BRStop(error); return; }
		if (!m_BRInput) { BRStop("INPUT_NULL"); return; }
		m_BRReport.m_Nonce = m_BRInput.m_Nonce;
		m_BRReport.m_World = GetGame().GetWorldName(); m_BRReport.m_World.ToLower();
		if (!m_BRInput.m_Objects || m_BRInput.m_Objects.Count() != 28 || m_BRInput.m_World != m_BRReport.m_World) { BRStop("INPUT_SCOPE"); return; }
		for (i = 0; i < 28; i++)
		{
			spec = m_BRInput.m_Objects[i];
			if (!spec || !spec.m_Indices || !spec.m_Transform) { BRStop("SPEC_NULL"); return; }
			if (spec.m_RoadIndex != i || spec.m_Transform.Count() != 12 || spec.m_Indices.Count() < 1 || spec.m_Indices.Count() > 256) { BRStop("SPEC_SCOPE"); return; }
			for (j = 0; j < spec.m_Indices.Count(); j++)
				if (spec.m_Indices[j] < 0 || spec.m_Indices[j] >= 256) { BRStop("INDEX_SCOPE"); return; }
		}
		BRSave("WAITING_PLAYER", "");
	}
	void BRMove()
	{
		BRSpec spec = m_BRInput.m_Objects[m_BRIndex];
		vector pos = Vector(spec.m_Transform[9], spec.m_Transform[10] + 10, spec.m_Transform[11]);
		float floorY = GetGame().SurfaceY(pos[0], pos[2]) + 2;
		if (pos[1] < floorY) pos[1] = floorY;
		m_BRPlayer.SetAllowDamage(false); m_BRPlayer.SetPosition(pos);
		m_BRMoveTime = GetGame().GetTime(); m_BRMoving = true;
	}
	void BRCapture()
	{
		BRSpec spec = m_BRInput.m_Objects[m_BRIndex];
		BRObject row = new BRObject;
		BRPoint point;
		Object obj; Object target;
		LOD roadway;
		array<float> matrix;
		vector center = Vector(spec.m_Transform[9], spec.m_Transform[10], spec.m_Transform[11]);
		vector modelPoint;
		string name; int i; int lodMatches; int vertexIndex;
		row.m_RoadIndex = m_BRIndex; row.m_Shape = spec.m_Shape;
		row.m_MoveTime = m_BRMoveTime; row.m_CaptureTime = GetGame().GetTime();
		row.m_PlayerID = m_BRPlayer.GetID(); row.m_Player = BRArray(m_BRPlayer.GetPosition());
		m_BRReport.m_Objects.Insert(row);
		if (vector.Distance(m_BRPlayer.GetPosition(), center) > 100) { row.m_Status = "OBSERVER_DISTANCE"; return; }
		m_BRFound.Clear(); m_BRCargos.Clear(); m_BRUnique.Clear();
		GetGame().GetObjectsAtPosition3D(center, 100, m_BRFound, m_BRCargos);
		row.m_FoundCount = m_BRFound.Count(); row.m_CargoCount = m_BRCargos.Count();
		if (row.m_FoundCount > 4096 || row.m_CargoCount > 0) { row.m_Status = "INVENTORY_CAP"; return; }
		for (i = 0; i < m_BRFound.Count(); i++)
		{
			obj = m_BRFound[i];
			if (!obj || m_BRUnique.Find(obj) != -1) continue;
			m_BRUnique.Insert(obj);
			if (BRShape(obj) != spec.m_Shape) continue;
			matrix = BRMatrix(obj); row.m_CandidatePoses.Insert(matrix);
			if (BRPose(matrix, spec.m_Transform, false) || BRPose(matrix, spec.m_Transform, true)) { row.m_Matches++; target = obj; }
		}
		if (row.m_Matches != 1 || !target) { row.m_Status = "TARGET_NOT_UNIQUE"; return; }
		row.m_NativeID = target.GetID(); row.m_Transform = BRMatrix(target);
		if (BRPose(row.m_Transform, spec.m_Transform, false)) row.m_PoseOrders.Insert("row");
		if (BRPose(row.m_Transform, spec.m_Transform, true)) row.m_PoseOrders.Insert("column");
		row.m_BoundingCenter = BRArray(target.GetBoundingCenter());
		m_BRLods.Clear();
		if (!target.GetLODS(m_BRLods) || m_BRLods.Count() > 32) { row.m_Status = "LOD_LIST"; return; }
		for (i = 0; i < m_BRLods.Count(); i++)
		{
			name = target.GetLODName(m_BRLods[i]); name.ToLower(); row.m_LodNames.Insert(name);
			if (name == LOD.NAME_ROADWAY) { roadway = m_BRLods[i]; lodMatches++; row.m_RoadwayIndex = i; }
		}
		if (lodMatches != 1 || !roadway) { row.m_Status = "ROADWAY_NOT_UNIQUE"; return; }
		for (i = 0; i < spec.m_Indices.Count(); i++)
		{
			vertexIndex = spec.m_Indices[i]; modelPoint = roadway.GetVertexPosition(vertexIndex);
			point = new BRPoint; point.m_Index = vertexIndex; point.m_Local = BRArray(modelPoint);
			point.m_World = BRArray(target.ModelToWorld(modelPoint));
			point.m_GameWorld = BRArray(GetGame().ObjectModelToWorld(target, modelPoint));
			row.m_Points.Insert(point);
		}
		row.m_Status = "OBSERVED";
	}
	override PlayerBase CreateCharacter(PlayerIdentity identity, vector pos, ParamsReadContext ctx, string characterName)
	{
		pos = "6144 0 6144"; pos[1] = GetGame().SurfaceY(pos[0], pos[2]) + 1;
		return super.CreateCharacter(identity, pos, ctx, characterName);
	}
	override void OnUpdate(float timeslice)
	{
		super.OnUpdate(timeslice);
		if (m_BRDone) return;
		if (!m_BRInitialized) BRLoad();
		if (m_BRDone) return;
		if (!m_BRPlayer && GetGame().GetTime() - m_BRReport.m_Started > 240000) { BRStop("PLAYER_DEADLINE"); return; }
		if (m_BRPlayer && GetGame().GetTime() - m_BRReport.m_Adopted > 225000) { BRStop("MISSION_DEADLINE"); return; }
		m_BRPlayers.Clear(); GetGame().GetPlayers(m_BRPlayers);
		if (m_BRPlayers.Count() == 0 && !m_BRPlayer) return;
		if (m_BRPlayers.Count() != 1) { BRStop("PLAYER_COUNT"); return; }
		if (!m_BRPlayer) { m_BRPlayer = m_BRPlayers[0]; m_BRReport.m_Adopted = GetGame().GetTime(); }
		if (m_BRPlayer != m_BRPlayers[0] || !m_BRPlayer.IsAlive()) { BRStop("PLAYER_CHANGED_OR_DEAD"); return; }
		if (!m_BRMoving) { BRMove(); return; }
		if (GetGame().GetTime() - m_BRMoveTime < 5000) return;
		BRCapture(); m_BRIndex++; m_BRMoving = false;
		if (m_BRIndex == 28) { m_BRDone = true; BRSave("CAPTURED", ""); return; }
		BRSave("RUNNING", "");
	}
};

Mission CreateCustomMission(string path) { return new BalticBridgeLodMission(); }
