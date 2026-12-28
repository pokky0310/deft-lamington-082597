using Microsoft.CodeAnalysis;
using Microsoft.CodeAnalysis.CSharp;
using System.Text.Json;
using World159.U04;
static void Check(bool condition,string message){if(!condition)throw new InvalidDataException(message);}
static void Same(FloorResult a,JsonElement b,string info){
    if(b.ValueKind==JsonValueKind.Number){Check(a.Kind==FloorKind.Floor&&Math.Abs(a.Height-b.GetDouble())<1e-10,info);}
    else Check((b.GetString()=="undefined"&&a.Kind==FloorKind.Undefined)||(b.GetString()=="blocked"&&a.Kind==FloorKind.Blocked),info);
}
var doc=JsonDocument.Parse(File.ReadAllText(args[0]));var root=doc.RootElement;
GarageState Read(JsonElement t)=>new GarageState{WalkFloor=t.GetProperty("walkFloor").GetDouble(),InPassenger=t.GetProperty("inPassenger").GetBoolean(),AtHouse=t.GetProperty("atHouse").GetBoolean(),ParkingState=t.GetProperty("state").GetString()!,PassengerY=t.GetProperty("passengerY").GetDouble(),Door=t.GetProperty("passengerDoor").GetDouble(),Phase=Enum.Parse<LiftPhase>(t.GetProperty("passengerPhase").GetString()!,true)};
var states=root.GetProperty("states").EnumerateArray().Select(Read).ToArray();
int floor=0,liftFrames=0;
foreach(var row in root.GetProperty("rows").EnumerateArray()){
    var s=states[row.GetProperty("s").GetInt32()];double x=row.GetProperty("x").GetDouble(),y=row.GetProperty("y").GetDouble(),z=row.GetProperty("z").GetDouble();
    Same(GarageRules.GarageFloor(s,x,y,z),row.GetProperty("garage"),$"Garage case {floor}");Same(GarageRules.PassengerFloor(s,x,y,z),row.GetProperty("passenger"),$"Passenger case {floor}");floor++;
}
foreach(var lift in root.GetProperty("lifts").EnumerateArray()){
    double a=lift.GetProperty("from").GetDouble(),b=lift.GetProperty("to").GetDouble();
    var s=new GarageState{PassengerY=a,InPassenger=true};
    Check(GarageRules.RequestLift(s,b),"Original lift destination failed");
    foreach(var row in lift.GetProperty("trace").EnumerateArray()){
        GarageRules.TickLift(s,1.0/60);Check(s.Phase==Enum.Parse<LiftPhase>(row.GetProperty("phase").GetString()!,true),"Lift phase");
        Check(Math.Abs(s.PassengerY-row.GetProperty("y").GetDouble())<1e-9&&Math.Abs(s.Door-row.GetProperty("door").GetDouble())<1e-9&&Math.Abs(s.T-row.GetProperty("t").GetDouble())<1e-9,"Lift pose");liftFrames++;
    }
    Check(s.Phase==LiftPhase.Idle&&Math.Abs(s.PassengerY-b)<1e-9,"Lift arrival");
}
Check(floor==14400&&liftFrames==1561,"Unexpected oracle size");
Check(GarageRules.Ground(new GarageState(),2.8,0,4.95).Kind==FloorKind.Floor,"Original B1 spawn blocked");
Check(Math.Abs(GarageRules.Speed(1,false,true,0,0)-1.85)<1e-9,"Walk");
Check(Math.Abs(GarageRules.Speed(1,true,true,0,0)-5)<1e-9,"Run");
Check(Math.Abs(GarageRules.JumpHeight(GarageRules.JumpDuration*.49)-1.05)<1e-9,"Jump apex");
Check(GarageRules.JumpHeight(GarageRules.JumpDuration)==0,"Jump landing");
Console.WriteLine($"U04_NATIVE_RULES_PASS {floor} original ground cases x 2, {liftFrames} original lift frames; speed/jump/spawn checks passed. Pure C#; not Unity engine execution.");

if(args.Length>1){
    string dir=args[1];var files=Directory.GetFiles(Path.Combine(dir,"Scripts","U04"),"*.cs").Concat(Directory.GetFiles(Path.Combine(dir,"Editor"),"World159U04*.cs")).Concat(new[]{Path.Combine(dir,"Editor","World159CapturedSubtreeEditor.cs")}).ToArray();
    foreach(var file in files){var tree=CSharpSyntaxTree.ParseText(File.ReadAllText(file),path:file);var errors=tree.GetDiagnostics().Where(x=>x.Severity==DiagnosticSeverity.Error).ToArray();Check(errors.Length==0,string.Join("\n",errors.Select(x=>x.ToString())));}
    Console.WriteLine($"U04_CSHARP_SYNTAX_PASS {files.Length} scripts (syntax only, Unity API/engine compilation not verified).");
}
