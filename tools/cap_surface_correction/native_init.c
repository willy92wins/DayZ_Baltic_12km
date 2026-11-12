// Headless read of four existing WRP objects. No player, spawn or camera.
class QCSpec
{
 int m_Id; string m_Shape; int m_Count; ref array<float> m_Transform;
};
class QCInput
{
 string m_Nonce; string m_World; ref array<ref QCSpec> m_Objects;
};
class QCPoint
{
 int m_Index; ref array<float> m_Local; ref array<float> m_World; ref array<float> m_GameWorld;
};
class QCObject
{
 int m_Id; int m_Pass; int m_Time; int m_NativeID; int m_Found; int m_Matches;
 string m_Shape; string m_Status; ref array<float> m_Transform;
 ref array<string> m_Lods = new array<string>;
 ref array<ref array<float>> m_Candidates = new array<ref array<float>>;
 ref array<ref QCPoint> m_Points = new array<ref QCPoint>;
};
class QCReport
{
 string m_Nonce; string m_World; string m_Status; string m_Error; int m_Started; int m_Finished;
 ref array<ref QCObject> m_Objects = new array<ref QCObject>;
};
void main() {}
class BalticQ11CapsMission : MissionServer
{
 ref QCInput m_QInput;
 ref QCReport m_QReport = new QCReport;
 bool m_QLoaded; bool m_QDone; int m_QIndex; int m_QPass; int m_QPrevious;
 array<float> QVec(vector v)
 {
  array<float> a = new array<float>; a.Insert(v[0]); a.Insert(v[1]); a.Insert(v[2]); return a;
 }
 array<float> QMatrix(Object obj)
 {
  vector matrix[4]; int i; int j; array<float> a = new array<float>; obj.GetTransform(matrix);
  for (i = 0; i < 4; i++)
  {
   for (j = 0; j < 3; j++)
   {
    a.Insert(matrix[i][j]);
   }
  }
  return a;
 }
 bool QPose(array<float> a, array<float> b)
 {
  int i; float d; float tolerance;
  if (!a || !b || a.Count() != 12 || b.Count() != 12) return false;
  for (i = 0; i < 12; i++)
  {
   tolerance = 0.00001; if (i >= 9) tolerance = 0.001;
   d = a[i] - b[i]; if (d != d || d > tolerance || d < -tolerance) return false;
  }
  return true;
 }
 void QSave(string status, string error)
 {
  string writeError; m_QDone = true; m_QReport.m_Status = status; m_QReport.m_Error = error;
  m_QReport.m_Finished = GetGame().GetTime();
  if (!JsonFileLoader<QCReport>.SaveFile("$profile:baltic-q11-" + m_QReport.m_Nonce + ".json", m_QReport, writeError)) Print("BALTIC_Q11_WRITE_FAILED " + writeError);
  else Print("BALTIC_Q11_DONE " + m_QReport.m_Nonce + " " + status);
 }
 void QLoad()
 {
  string error; int i; QCSpec spec;
  m_QLoaded = true; m_QReport.m_Started = GetGame().GetTime(); m_QInput = new QCInput;
  if (!JsonFileLoader<QCInput>.LoadFile("$mission:q11-input.json", m_QInput, error)) { QSave("INCONCLUSIVE", error); return; }
  m_QReport.m_Nonce = m_QInput.m_Nonce; m_QReport.m_World = GetGame().GetWorldName(); m_QReport.m_World.ToLower();
  if (!m_QInput.m_Objects || m_QInput.m_Objects.Count() != 4 || m_QInput.m_World != m_QReport.m_World) { QSave("INCONCLUSIVE", "SCOPE"); return; }
  for (i = 0; i < 4; i++)
  {
   spec = m_QInput.m_Objects[i];
   if (!spec || !spec.m_Transform || spec.m_Transform.Count() != 12 || spec.m_Count < 1 || spec.m_Count > 1024) { QSave("INCONCLUSIVE", "SPEC"); return; }
  }
 }
 void QCapture()
 {
  QCSpec spec = m_QInput.m_Objects[m_QIndex]; QCObject row = new QCObject;
  array<Object> found = new array<Object>; array<Object> unique = new array<Object>; array<CargoBase> cargos = new array<CargoBase>;
  array<LOD> lods = new array<LOD>; Object obj; Object target; LOD roadway; string shape; string name;
  int i; int lodMatches; vector point; QCPoint value;
  row.m_Id = spec.m_Id; row.m_Pass = m_QPass; row.m_Time = GetGame().GetTime(); row.m_Shape = spec.m_Shape; row.m_Status = "INCONCLUSIVE"; m_QReport.m_Objects.Insert(row);
  GetGame().GetObjectsAtPosition3D(Vector(spec.m_Transform[9], spec.m_Transform[10], spec.m_Transform[11]), 100, found, cargos);
  row.m_Found = found.Count();
  if (found.Count() > 4096) { QSave("INCONCLUSIVE", "INVENTORY"); return; }
  for (i = 0; i < found.Count(); i++)
  {
   obj = found[i]; if (!obj || unique.Find(obj) != -1) continue; unique.Insert(obj);
   shape = obj.GetShapeName(); shape.Replace("\\", "/"); shape.ToLower();
   if (shape == spec.m_Shape)
   {
    row.m_Candidates.Insert(QMatrix(obj));
    if (QPose(QMatrix(obj), spec.m_Transform)) { row.m_Matches++; target = obj; }
   }
  }
  if (row.m_Matches != 1 || !target)
  {
   if (row.m_Candidates.Count() == 1) QSave("FAILED", "STALE_OR_WRONG_POSE");
   else QSave("INCONCLUSIVE", "OBJECT_NOT_UNIQUE");
   return;
  }
  row.m_NativeID = target.GetID(); row.m_Transform = QMatrix(target);
  if (!target.GetLODS(lods) || lods.Count() > 32) { QSave("INCONCLUSIVE", "LODS"); return; }
  for (i = 0; i < lods.Count(); i++)
  {
   name = target.GetLODName(lods[i]); name.ToLower(); row.m_Lods.Insert(name);
   if (name == LOD.NAME_ROADWAY) { roadway = lods[i]; lodMatches++; }
  }
  if (lodMatches != 1 || !roadway) { QSave("INCONCLUSIVE", "ROADWAY"); return; }
  for (i = 0; i < spec.m_Count; i++)
  {
   point = roadway.GetVertexPosition(i); value = new QCPoint; value.m_Index = i; value.m_Local = QVec(point);
   value.m_World = QVec(target.ModelToWorld(point)); value.m_GameWorld = QVec(GetGame().ObjectModelToWorld(target, point)); row.m_Points.Insert(value);
  }
  row.m_Status = "OBSERVED";
 }
 override void OnUpdate(float timeslice)
 {
  int now; super.OnUpdate(timeslice); if (m_QDone) return; if (!m_QLoaded) QLoad(); if (m_QDone) return;
  now = GetGame().GetTime();
  if (now - m_QReport.m_Started > 60000) { QSave("INCONCLUSIVE", "DEADLINE"); return; }
  if (now - m_QReport.m_Started < 5000 || (m_QPass == 1 && now - m_QPrevious < 5000)) return;
  QCapture(); if (m_QDone) return; m_QIndex++;
  if (m_QIndex != 4) return;
  if (m_QPass == 0) { m_QPrevious = GetGame().GetTime(); m_QPass = 1; m_QIndex = 0; }
  else QSave("CAPTURED", "");
 }
};
Mission CreateCustomMission(string path) { return new BalticQ11CapsMission(); }
