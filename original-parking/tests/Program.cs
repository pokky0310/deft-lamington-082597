using System.Text.Json;
using Microsoft.CodeAnalysis;
using Microsoft.CodeAnalysis.CSharp;
using World159.U10;
static void Check(bool value,string what){if(!value)throw new Exception(what);}
static double N(JsonElement e,string k)=>e.GetProperty(k).GetDouble();
static string S(JsonElement e,string k)=>e.GetProperty(k).GetString();
static void Near(double a,double b,string context){Check(Math.Abs(a-b)<1e-9,$"{context}: {a:R} != {b:R}");}
var oracle=JsonDocument.Parse(File.ReadAllText(args[0])).RootElement;
var ids=oracle.GetProperty("ids").EnumerateArray().Select(x=>x.GetString()).ToArray();
int plans=0,poses=0,b4=0,runs=0;
foreach(var c in oracle.GetProperty("tests").EnumerateArray()){
 var input=c.GetProperty("favorite").EnumerateArray().Select(x=>x.GetString()).ToArray();var slots=ParkingRules.Normalize(ids,input);
 Check(slots.SequenceEqual(c.GetProperty("slots").EnumerateArray().Select(x=>x.GetString())),"favorite sanitation");
 var used=new HashSet<string>();
 foreach(var row in c.GetProperty("cars").EnumerateArray()){
  var r=row.GetProperty("plan");var p=ParkingRules.Plan(ids,slots,S(r,"id"));Check(used.Add(p.number),"duplicate bay");
  Check(p.number==S(r,"number")&&p.favorite==r.GetProperty("favorite").GetBoolean()&&p.deck==N(r,"deck")&&p.slot==N(r,"slot")&&p.side==N(r,"side"),"plan metadata");
  if(p.favorite)Check(p.favoriteIndex==N(r,"favoriteIndex"),"favorite index");
  Near(p.x,N(r,"x"),"plan x");Near(p.y,N(r,"y"),"plan y");Near(p.z,N(r,"z"),"plan z");Near(p.yaw,N(r,"yaw"),"plan yaw");plans++;if(p.deck==2)b4++;
  foreach(var a in row.GetProperty("poses").EnumerateArray()){
   var q=a.GetProperty("p");var t=ParkingRules.Pose(p,N(a,"t"));
   Near(t.x,N(q,"x"),"x");Near(t.y,N(q,"y"),"y");Near(t.z,N(q,"z"),"z");Near(t.yaw,N(q,"yaw"),"yaw");
   Near(t.@lock,N(q,"lock"),"lock");Near(t.sideShift,N(q,"sideShift"),"sideShift");Check(t.phase==S(q,"phase"),"phase");
   Near(t.cradleY,q.TryGetProperty("cradleY",out var cy)?cy.GetDouble():N(q,"y"),"cradleY");poses++;
  }
  foreach(var dt in new[]{1d/30,1d/60,1d/120}){
   var run=new ParkingRun();Check(run.StartPark(p)&&!run.StartPark(p)&&!run.StartRetrieve(p),"park transition");
   for(int j=0;run.Busy&&j<3000;j++)run.Tick(dt);Check(run.Status==ParkingStatus.Parked,"park end");
   Check(run.StartRetrieve(p),"retrieve start");for(int j=0;run.Busy&&j<3000;j++)run.Tick(dt);Check(run.Status==ParkingStatus.Ready&&run.Clock==0,"retrieve end");runs++;
  }
 }
 Check(used.Count==26,"catalog coverage");
}
Check(ParkingRules.NearTerminal(2.8,0,7.15,true,false,false,0)&&!ParkingRules.NearTerminal(2.8,0,7.15,true,true,false,0)&&!ParkingRules.NearTerminal(2.8,-28,7.15,true,false,false,-28),"terminal gate");
Check(!ParkingRules.SafeToPark(0,0)&&ParkingRules.SafeToPark(2.8,7.15),"safe platform gate");
Check(plans==104&&poses==2704&&runs==312&&b4>0,"inventory");
Console.WriteLine($"U10_PARKING_SOURCE_PARITY_PASS catalog={ids.Length} plans={plans} poses={poses} B4={b4} round_trips={runs}");
foreach(string path in args.Skip(1)){
 var errors=CSharpSyntaxTree.ParseText(File.ReadAllText(path),path:path).GetDiagnostics().Where(x=>x.Severity==DiagnosticSeverity.Error).ToArray();Check(errors.Length==0,string.Join("\n",errors.Select(x=>x.ToString())));
}
Console.WriteLine("U10_CSHARP_SYNTAX_PASS; not Unity API compilation or Play Mode");
