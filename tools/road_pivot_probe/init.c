// Disposable server-side measurement. No road creation, movement or PASS claim.
class BPPoseSpec
{
	string m_Shape;
	ref array<ref array<float>> m_Raw;
	ref array<ref array<float>> m_Origin;
};
class BPQuery
{
	int m_Index;
	ref array<float> m_Position;
};
class BPInput
{
	string m_Nonce;
	string m_Arm;
	string m_World;
	ref array<ref BPPoseSpec> m_Objects;
	ref array<ref BPQuery> m_Queries;
};
class BPObject
{
	string m_Shape;
	string m_Type;
	int m_NativeID;
	int m_BoundIndex = -1;
	ref array<float> m_Position = new array<float>;
	ref array<float> m_Transform = new array<float>;
	ref array<ref array<float>> m_RawWorld = new array<ref array<float>>;
	ref array<ref array<float>> m_OriginWorld = new array<ref array<float>>;
	ref array<ref array<float>> m_RawGameWorld = new array<ref array<float>>;
	ref array<ref array<float>> m_OriginGameWorld = new array<ref array<float>>;
};
class BPSurface
{
	int m_Query;
	int m_Direction;
	bool m_Ok;
	float m_Height;
	float m_NormalX;
	float m_NormalZ;
	float m_Terrain;
	float m_RoadY;
	string m_Shape;
	int m_NativeID;
	int m_BoundIndex = -1;
};
class BPReport
{
	string m_Status;
	string m_Error;
	string m_Nonce;
	string m_Arm;
	string m_World;
	float m_Started;
	float m_Finished;
	float m_BankRadius = 250;
	ref array<float> m_BankCentre = {200, 100, 300};
	ref array<ref array<float>> m_Players = new array<ref array<float>>;
	ref array<ref BPObject> m_Objects = new array<ref BPObject>;
	ref array<ref BPSurface> m_Surfaces = new array<ref BPSurface>;
};

void main() {}

class BalticPivotMission : MissionServer
{
	ref BPInput m_BPInput;
	ref BPReport m_BPReport;
	ref array<Man> m_BPPlayers = new array<Man>;
	ref array<Object> m_BPObjects = new array<Object>;
	ref array<Object> m_BPBank = new array<Object>;
	ref array<Object> m_BPTargets = new array<Object>;
	ref array<CargoBase> m_BPProxyCargos = new array<CargoBase>;
	ref SurfaceDetectionParameters m_BPParams;
	ref SurfaceDetectionResult m_BPResult;
	float m_BPElapsed;
	float m_BPStable;
	bool m_BPDone;

	array<float> BPArray(vector value)
	{
		array<float> result = new array<float>;
		result.Insert(value[0]);
		result.Insert(value[1]);
		result.Insert(value[2]);
		return result;
	}

	vector BPVector(array<float> value)
	{
		return Vector(value[0], value[1], value[2]);
	}

	string BPShape(Object object)
	{
		string shape = object.GetShapeName();
		shape.Replace("\\", "/");
		shape.ToLower();
		return shape;
	}

	void BPSave(string status, string error)
	{
		string writeError;
		string outputPath;
		m_BPReport.m_Status = status;
		m_BPReport.m_Error = error;
		m_BPReport.m_Finished = GetGame().GetTime();
		if (m_BPReport.m_Nonce == "")
		{
			Print("BALTIC_PIVOT_INPUT_FAILED " + error);
			return;
		}
		outputPath = "$profile:baltic-pivot-" + m_BPReport.m_Nonce + ".json";
		if (!JsonFileLoader<BPReport>.SaveFile(outputPath, m_BPReport, writeError))
			Print("BALTIC_PIVOT_WRITE_FAILED " + writeError);
	}

	void BPCapture()
	{
		string error;
		string targetError;
		vector centre;
		vector matrix[4];
		vector point;
		Object object;
		BPObject row;
		BPPoseSpec spec;
		BPSurface surface;
		int i;
		int j;
		int k;
		int matchIndex;
		int matches;
		int direction;
		m_BPInput = new BPInput;
		m_BPReport = new BPReport;
		m_BPReport.m_Started = GetGame().GetTime();
		if (!JsonFileLoader<BPInput>.LoadFile("$mission:pivot-input.json", m_BPInput, error))
		{
			BPSave("INCONCLUSIVE", error);
			return;
		}
		m_BPReport.m_Nonce = m_BPInput.m_Nonce;
		m_BPReport.m_Arm = m_BPInput.m_Arm;
		m_BPReport.m_World = GetGame().GetWorldName();
		BPSave("STARTED", "");
		if (m_BPReport.m_World != m_BPInput.m_World || m_BPInput.m_Objects.Count() != 3 || m_BPInput.m_Queries.Count() > 1024)
		{
			BPSave("INCONCLUSIVE", "INPUT_SCOPE");
			return;
		}
		for (i = 0; i < m_BPPlayers.Count(); i++)
			m_BPReport.m_Players.Insert(BPArray(m_BPPlayers[i].GetPosition()));
		GetGame().GetObjectsAtPosition3D("200 100 300", 250, m_BPObjects, m_BPProxyCargos);
		if (m_BPObjects.Count() > 1024 || m_BPProxyCargos.Count() > 0)
		{
			BPSave("INCONCLUSIVE", "INVENTORY_CAP_OR_CARGO");
			return;
		}
		for (i = 0; i < m_BPObjects.Count(); i++)
		{
			object = m_BPObjects[i];
			if (object && m_BPBank.Find(object) == -1)
				m_BPBank.Insert(object);
		}
		for (j = 0; j < 3; j++)
		{
			spec = m_BPInput.m_Objects[j];
			matches = 0;
			object = null;
			for (i = 0; i < m_BPBank.Count(); i++)
			{
				if (BPShape(m_BPBank[i]) == spec.m_Shape)
				{
					object = m_BPBank[i];
					matches++;
				}
			}
			if (matches > 1 || spec.m_Raw.Count() != spec.m_Origin.Count() || spec.m_Raw.Count() > 256)
			{
				BPSave("INCONCLUSIVE", "AMBIGUOUS_OR_INPUT_POINTS");
				return;
			}
			m_BPTargets.Insert(object);
			if (matches == 0 && m_BPInput.m_Arm == "candidate")
				targetError = "TARGET_MISSING " + spec.m_Shape;
			if (matches != 0 && m_BPInput.m_Arm == "control")
				targetError = "CONTROL_TARGET_PRESENT " + spec.m_Shape;
		}
		for (i = 0; i < m_BPBank.Count(); i++)
		{
			object = m_BPBank[i];
			row = new BPObject;
			row.m_Shape = BPShape(object);
			row.m_Type = object.GetType();
			row.m_NativeID = object.GetID();
			row.m_Position = BPArray(object.GetPosition());
			object.GetTransform(matrix);
			for (j = 0; j < 4; j++)
			{
				for (k = 0; k < 3; k++)
					row.m_Transform.Insert(matrix[j][k]);
			}
			matchIndex = m_BPTargets.Find(object);
			row.m_BoundIndex = matchIndex;
			if (matchIndex >= 0)
			{
				spec = m_BPInput.m_Objects[matchIndex];
				for (j = 0; j < spec.m_Raw.Count(); j++)
				{
					if (spec.m_Raw[j].Count() != 3 || spec.m_Origin[j].Count() != 3)
					{
						BPSave("INCONCLUSIVE", "POINT_ARITY");
						return;
					}
					point = BPVector(spec.m_Raw[j]);
					row.m_RawWorld.Insert(BPArray(object.ModelToWorld(point)));
					row.m_RawGameWorld.Insert(BPArray(GetGame().ObjectModelToWorld(object, point)));
					point = BPVector(spec.m_Origin[j]);
					row.m_OriginWorld.Insert(BPArray(object.ModelToWorld(point)));
					row.m_OriginGameWorld.Insert(BPArray(GetGame().ObjectModelToWorld(object, point)));
				}
			}
			m_BPReport.m_Objects.Insert(row);
		}
		if (targetError != "")
		{
			BPSave("INCONCLUSIVE", targetError);
			return;
		}
		m_BPParams = new SurfaceDetectionParameters;
		m_BPResult = new SurfaceDetectionResult;
		m_BPParams.type = SurfaceDetectionType.Roadway;
		m_BPParams.includeWater = false;
		m_BPParams.syncMode = UseObjectsMode.Wait;
		for (i = 0; i < m_BPInput.m_Queries.Count(); i++)
		{
			if (GetGame().GetTime() - m_BPReport.m_Started > 60000)
			{
				BPSave("INCONCLUSIVE", "CAPTURE_DEADLINE");
				return;
			}
			if (m_BPInput.m_Queries[i].m_Position.Count() != 3)
			{
				BPSave("INCONCLUSIVE", "QUERY_ARITY");
				return;
			}
			point = BPVector(m_BPInput.m_Queries[i].m_Position);
			for (direction = 0; direction < 3; direction++)
			{
				point[1] = 250;
				m_BPParams.rsd = RoadSurfaceDetection.UNDER;
				if (direction == 1)
				{
					point[1] = -10;
					m_BPParams.rsd = RoadSurfaceDetection.ABOVE;
				}
				if (direction == 2)
				{
					point[1] = 199;
					m_BPParams.rsd = RoadSurfaceDetection.ABOVE;
				}
				m_BPParams.position = point;
				m_BPResult.object = null;
				m_BPResult.height = 0;
				m_BPResult.normalX = 0;
				m_BPResult.normalZ = 0;
				surface = new BPSurface;
				surface.m_Query = m_BPInput.m_Queries[i].m_Index;
				surface.m_Direction = direction;
				surface.m_Ok = GetGame().GetSurface(m_BPParams, m_BPResult);
				surface.m_Height = m_BPResult.height;
				surface.m_NormalX = m_BPResult.normalX;
				surface.m_NormalZ = m_BPResult.normalZ;
				surface.m_Terrain = GetGame().SurfaceY(point[0], point[2]);
				surface.m_RoadY = GetGame().SurfaceRoadY3D(point[0], point[1], point[2], m_BPParams.rsd);
				if (surface.m_Ok && m_BPResult.object)
				{
					surface.m_Shape = BPShape(m_BPResult.object);
					surface.m_NativeID = m_BPResult.object.GetID();
					surface.m_BoundIndex = m_BPTargets.Find(m_BPResult.object);
				}
				m_BPReport.m_Surfaces.Insert(surface);
			}
		}
		BPSave("CAPTURED", "");
	}

	override PlayerBase CreateCharacter(PlayerIdentity identity, vector pos, ParamsReadContext ctx, string characterName)
	{
		pos = "200 0 300";
		pos[1] = GetGame().SurfaceY(pos[0], pos[2]) + 0.2;
		return super.CreateCharacter(identity, pos, ctx, characterName);
	}

	override void OnUpdate(float timeslice)
	{
		super.OnUpdate(timeslice);
		if (m_BPDone)
			return;
		m_BPElapsed += timeslice;
		m_BPPlayers.Clear();
		GetGame().GetPlayers(m_BPPlayers);
		if (m_BPPlayers.Count() == 0)
		{
			m_BPStable = 0;
			return;
		}
		if (vector.Distance(m_BPPlayers[0].GetPosition(), "200 3 300") > 100)
		{
			m_BPStable = 0;
			return;
		}
		m_BPStable += timeslice;
		if (m_BPStable >= 10)
		{
			m_BPDone = true;
			BPCapture();
		}
	}
};

Mission CreateCustomMission(string path)
{
	return new BalticPivotMission;
}
