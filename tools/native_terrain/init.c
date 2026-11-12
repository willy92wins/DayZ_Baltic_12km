// Server-only fixed terrain queries. No player, object or camera operations.
class BTSpec
{
	int m_Id;
	float m_X;
	float m_Z;
};
class BTInput
{
	string m_Nonce;
	string m_World;
	ref array<ref BTSpec> m_Points;
};
class BTPoint
{
	int m_Id;
	float m_X;
	float m_Z;
	float m_First;
	float m_Second;
};
class BTReport
{
	string m_Nonce;
	string m_World;
	string m_Status;
	string m_Error;
	int m_Started;
	int m_FirstStarted;
	int m_FirstFinished;
	int m_SecondStarted;
	int m_Finished;
	ref array<ref BTPoint> m_Points = new array<ref BTPoint>;
};
void main() {}
class BalticTerrainSamplesMission : MissionServer
{
	ref BTInput m_BTInput;
	ref BTReport m_BTReport = new BTReport;
	bool m_BTInitialized;
	bool m_BTDone;
	int m_BTIndex;
	int m_BTPass;
	void BTSave(string status, string error)
	{
		string writeError;
		m_BTDone = true; m_BTReport.m_Status = status; m_BTReport.m_Error = error;
		m_BTReport.m_Finished = GetGame().GetTime();
		if (m_BTReport.m_Nonce == "") { Print("BALTIC_TERRAIN_INPUT_FAILED " + error); return; }
		if (!JsonFileLoader<BTReport>.SaveFile("$profile:baltic-terrain-" + m_BTReport.m_Nonce + ".json", m_BTReport, writeError))
			Print("BALTIC_TERRAIN_WRITE_FAILED " + writeError);
		else Print("BALTIC_TERRAIN_DONE " + m_BTReport.m_Nonce + " " + status);
	}
	void BTLoad()
	{
		string error; int i; BTSpec spec; BTPoint row;
		m_BTInitialized = true; m_BTReport.m_Started = GetGame().GetTime(); m_BTInput = new BTInput;
		if (!JsonFileLoader<BTInput>.LoadFile("$mission:terrain-input.json", m_BTInput, error)) { BTSave("INCONCLUSIVE", error); return; }
		if (!m_BTInput) { BTSave("INCONCLUSIVE", "INPUT_NULL"); return; }
		m_BTReport.m_Nonce = m_BTInput.m_Nonce; m_BTReport.m_World = GetGame().GetWorldName(); m_BTReport.m_World.ToLower();
		Print("BALTIC_TERRAIN_BEGIN " + m_BTReport.m_Nonce);
		if (!m_BTInput.m_Points || m_BTInput.m_Points.Count() != 933 || m_BTInput.m_World != m_BTReport.m_World) { BTSave("INCONCLUSIVE", "INPUT_SCOPE"); return; }
		for (i = 0; i < 933; i++)
		{
			spec = m_BTInput.m_Points[i];
			if (!spec || spec.m_Id != i || spec.m_X != spec.m_X || spec.m_Z != spec.m_Z || spec.m_X <= 0 || spec.m_X >= 12282 || spec.m_Z <= 0 || spec.m_Z >= 12282) { BTSave("INCONCLUSIVE", "POINT_SCOPE"); return; }
			row = new BTPoint; row.m_Id = spec.m_Id; row.m_X = spec.m_X; row.m_Z = spec.m_Z; m_BTReport.m_Points.Insert(row);
		}
	}
	override void OnUpdate(float timeslice)
	{
		int now; int count; float y; BTPoint row;
		super.OnUpdate(timeslice);
		if (m_BTDone) return;
		if (!m_BTInitialized) BTLoad();
		if (m_BTDone) return;
		now = GetGame().GetTime();
		if (now - m_BTReport.m_Started > 60000) { BTSave("INCONCLUSIVE", "MISSION_DEADLINE"); return; }
		if (m_BTPass == 0 && now - m_BTReport.m_Started < 5000) return;
		if (m_BTPass == 1 && now - m_BTReport.m_FirstFinished < 5000) return;
		if (m_BTIndex == 0)
		{
			if (m_BTPass == 0) m_BTReport.m_FirstStarted = now;
			else m_BTReport.m_SecondStarted = now;
		}
		for (count = 0; count < 64 && m_BTIndex < 933; count++)
		{
			row = m_BTReport.m_Points[m_BTIndex]; y = GetGame().SurfaceY(row.m_X, row.m_Z);
			if (y != y || y < -10000 || y > 10000) { BTSave("INCONCLUSIVE", "NONFINITE_HEIGHT"); return; }
			if (m_BTPass == 0) row.m_First = y;
			else row.m_Second = y;
			m_BTIndex++;
		}
		if (m_BTIndex != 933) return;
		if (m_BTPass == 0) { m_BTReport.m_FirstFinished = GetGame().GetTime(); m_BTIndex = 0; m_BTPass = 1; }
		else BTSave("CAPTURED", "");
	}
};
Mission CreateCustomMission(string path) { return new BalticTerrainSamplesMission(); }
