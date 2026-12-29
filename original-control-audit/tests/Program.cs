using System;
using System.IO;
using System.Text.Json;
using World159.U14;
using World159.U04;
using World159.U07;
static class Program {
 static void Near(double a,double b,string label){if(Math.Abs(a-b)>1e-9||double.IsNaN(a))throw new Exception(label+" "+a+" != "+b);}
 static void Check(bool v,string label){if(!v)throw new Exception(label);}
 static void Main(){
  var rows=JsonDocument.Parse(File.ReadAllText("original-control-audit/tests/oracle.json")).RootElement;
  var s=new ViewSteeringState();double yaw=0;int n=0;
  foreach(var row in rows.EnumerateArray()){
   string op=row.GetProperty("op").GetString();
   double D(string k)=>row.GetProperty(k).GetDouble();
   bool B(string k)=>row.GetProperty(k).GetBoolean();double result=0;
   switch(op){
    case "reset":s.Reset();yaw=D("yaw");break;
    case "drag":s.Drag(D("dx"),D("dy"),yaw,D("sensitivity"),D("pitchGain"),D("deadzone"),B("invertX"),B("invertY"),B("touch"),D("width"));break;
    case "step":yaw=s.Step(yaw,D("rate"),D("dt"));break;
    case "manual":s.TrackManual(D("delta"));yaw=ViewSteeringState.Wrap(yaw+D("delta"));break;
    case "release":s.Release();break;
    case "lift":result=s.ResolveLift(D("explicit"),B("held"));break;
    default:throw new Exception(op);
   }
   if(op!="lift")result=yaw;
   var e=row.GetProperty("expected");double E(string k)=>e.GetProperty(k).GetDouble();
   Near(yaw,E("yaw"),"yaw "+n);var t=e.GetProperty("target");
   if(t.ValueKind==JsonValueKind.Null)Check(!s.TargetYaw.HasValue,"null target "+n);else Near(s.TargetYaw.Value,t.GetDouble(),"target "+n);
   Near(s.Pitch,E("pitch"),"pitch "+n);Near(s.TurnRate,E("turnRate"),"rate "+n);Near(s.Lift,E("lift"),"lift "+n);
   Near(s.X,E("x"),"x "+n);Near(s.Y,E("y"),"y "+n);Check(s.Vertical==e.GetProperty("vertical").GetBoolean(),"vertical "+n);
   Near(result,E("result"),"result "+n);n++;
  }
  Check(n>=700,"oracle rows");
  // The return-to-spawn transaction must clear passenger-lift motion but preserve fleet state.
  foreach(LiftPhase phase in Enum.GetValues<LiftPhase>())foreach(string parking in new[]{"ready","parked","parking","retrieving"}){
   var g=new GarageState{WalkFloor=-20,PassengerY=3,From=-12,To=6.106,T=.3,Door=.5,Clock=1,InPassenger=true,AtHouse=true,Phase=phase,ParkingState=parking};
   g.ResetSpawn();Check(g.Phase==LiftPhase.Idle&&!g.InPassenger&&!g.AtHouse&&g.ParkingState==parking,"garage reset");
   Near(g.WalkFloor+g.PassengerY+g.From+g.To+g.Clock,0,"reset floor");Near(g.T,1,"reset progress");Near(g.Door,1,"reset door");Check(GarageRules.DoorReady(g,0),"B1 door");
  }
  // Fresh rig state is parked land, not an incomplete underwater/air blend.
  foreach(NexusMode mode in Enum.GetValues<NexusMode>()){
   var old=new NexusMorph();old.Update(mode,1,false);var fresh=new NexusMorph();fresh.Update(NexusMode.Land,0,true);
   Check(fresh.Mode==NexusMode.Land&&fresh.Progress==1&&fresh.GarageFold==1,"parked reset mode");Near(fresh.Weight(0),1,"land weight");Near(fresh.Weight(1)+fresh.Weight(2)+fresh.Weight(3),0,"special weights");
  }
  Console.WriteLine("WORLD159_U14_CORE_QA_PASS "+n+" original oracle steps; 16 passenger reset states; 4 morph reset cases");
 }
}
