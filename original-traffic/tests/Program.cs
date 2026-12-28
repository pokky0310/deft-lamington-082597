using System.Text.Json;
using Microsoft.CodeAnalysis;
using Microsoft.CodeAnalysis.CSharp;
using World159.U06;
var d=JsonSerializer.Deserialize<TrafficData>(File.ReadAllText(args[0]),new JsonSerializerOptions{IncludeFields=true})!;
TrafficSimulation.Validate(d);
if(d.signals.Length!=10||d.approaches.Length!=28||d.cars.Length!=150||d.routes.Length!=16||d.map.roads.Length!=283||d.addedWestStops!=19||d.approaches.Any(a=>a.lamps.Length!=3))throw new Exception("Original inventory mismatch");
var oracle=JsonDocument.Parse(File.ReadAllText(args[1])).RootElement;int frames=0,vehicles=0,signals=0;
static void Near(double v,double expected,string field){if(!double.IsFinite(v)||Math.Abs(v-expected)>1e-5)throw new Exception($"{field} {v:R} != {expected:R}");}
foreach(var test in oracle.EnumerateArray()){
 int count=test.GetProperty("count").GetInt32();var center=new Pose(test.GetProperty("x").GetDouble(),test.GetProperty("z").GetDouble());double radius=test.GetProperty("radius").GetDouble();var sim=new TrafficSimulation(d,count);int step=0;
 foreach(var f in test.GetProperty("frames").EnumerateArray()){
  int index=f.GetProperty("i").GetInt32();
  for(;step<=index;step++){sim.AdvanceClock(.1);sim.Step(.1,center,radius,step>=100&&step<180?new Pose(center.x+10,center.z+12):null);}
  int k=0;foreach(var car in f.GetProperty("cars").EnumerateArray()){var c=sim.cars[k++];Near(c.s,car[0].GetDouble(),$"s count {count} f {index} car {c.id}");Near(c.v,car[1].GetDouble(),"speed");Near(c.pose.x,car[2].GetDouble(),"x");Near(c.pose.z,car[3].GetDouble(),"z");Near(c.pose.yaw,car[4].GetDouble(),"yaw");vehicles++;}
  k=0;foreach(var color in f.GetProperty("signals").EnumerateArray()){if(sim.SignalPhase(d.approaches[k++]).ToString().ToLowerInvariant()!=color.GetString())throw new Exception("Signal mismatch");signals++;}frames++;
 }
}
// Independently exercise the repaired red west stop: start 3m before a stop at t=red.
var simulation=new TrafficSimulation(d,1);var a=simulation.cars[0];var stop=d.routes[a.route].stops[0];var r=d.routes[a.route];a.s=TrafficSimulation.Mod(stop.s-3,r.length);a.pose=TrafficSimulation.Sample(r,a.s);a.v=0;
while(simulation.SignalPhase(d.approaches[stop.approach])!=Phase.Red)simulation.AdvanceClock(.1);
double before=a.s;for(int i=0;i<30;i++)simulation.Step(.1,a.pose,500);
if(TrafficSimulation.Mod(a.s-before,r.length)>3.0001)throw new Exception("Red signal crossed");
Console.WriteLine($"U06_TRAFFIC_PASS frames={frames} vehicle_samples={vehicles} phase_samples={signals}; repaired red stop passed");
var assets=args[2];var files=Directory.GetFiles(Path.Combine(assets,"Scripts","U06"),"*.cs").Concat(Directory.GetFiles(Path.Combine(assets,"Editor"),"World159U06*.cs")).Concat(new[]{Path.Combine(assets,"Scripts","U04","World159U04GaragePlayer.cs"),Path.Combine(assets,"Scripts","U05","World159U05Driving.cs")}).ToArray();
foreach(var file in files){var errors=CSharpSyntaxTree.ParseText(File.ReadAllText(file),path:file).GetDiagnostics().Where(x=>x.Severity==DiagnosticSeverity.Error).ToArray();if(errors.Length>0)throw new Exception(string.Join("\n",errors.Select(x=>x.ToString())));}
Console.WriteLine($"U06_SYNTAX_PASS {files.Length} scripts; Unity API compile and device performance remain unverified.");
