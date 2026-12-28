using System.Text.Json;
using Microsoft.CodeAnalysis;
using Microsoft.CodeAnalysis.CSharp;
using World159.U07;
var config=JsonSerializer.Deserialize<RigData>(File.ReadAllText(args[0]),new JsonSerializerOptions{IncludeFields=true})!;
var oracle=JsonDocument.Parse(File.ReadAllText(args[1])).RootElement.GetProperty("frames");var morph=new NexusMorph();int frames=0,poses=0,states=0;
static void Near(double a,double b,string label){if(!double.IsFinite(a)||Math.Abs(a-b)>2e-8)throw new Exception($"{label} {a:R} != {b:R}");}
static double N(JsonElement row,int index)=>row[index].GetDouble();
if(config.nodeCount!=176||config.nodes.Length!=35)throw new Exception("Rig inventory mismatch");
foreach(var frame in oracle.EnumerateArray()){
 var mode=Enum.Parse<NexusMode>(frame.GetProperty("target").GetString()!,true);morph.Update(mode,frame.GetProperty("dt").GetDouble(),frame.GetProperty("park").GetBoolean());var state=frame.GetProperty("state");
 Near(morph.Progress,state.GetProperty("progress").GetDouble(),"progress frame "+frames);for(int i=0;i<4;i++){Near(morph.Weight(i),N(state.GetProperty("weights"),i),"weight");states++;}
 Near(morph.Weight(3)>0?0:morph.Spin,state.GetProperty("ringRoll").GetDouble(),"ring spin");
 int j=0;foreach(var expected in frame.GetProperty("poses").EnumerateArray()){
  var node=config.nodes[j++];var r=morph.Pose(node);
  Near(r.p.x,N(expected,0),node.role+" px f"+frames);Near(r.p.y,N(expected,1),node.role+" py");Near(r.p.z,N(expected,2),node.role+" pz");
  double dot=r.q.x*N(expected,3)+r.q.y*N(expected,4)+r.q.z*N(expected,5)+r.q.w*N(expected,6);Near(Math.Abs(dot),1,node.role+" quaternion");
  Near(r.s.x,N(expected,7),node.role+" sx");Near(r.s.y,N(expected,8),node.role+" sy");Near(r.s.z,N(expected,9),node.role+" sz");
  if(r.visible!=expected[10].GetBoolean())throw new Exception(node.role+" visibility f"+frames);poses++;
 }frames++;
}
var grid=new World159WaterGrid(File.ReadAllBytes(args[2]));if(grid.WetSamples!=22586)throw new Exception("Water sample count");
if(grid.Sample(-10000,0,out _)||grid.Hull(0,1400,0,out var ocean)==false||ocean.Depth<20)throw new Exception("Water domain or ocean hull check");
int safe=0,dry=0;for(int x=-960;x<904;x+=8)for(int z=-920;z<1600;z+=8){if(grid.Sample(x,z,out var w)){if(!(w.Depth>0))throw new Exception("Invalid wet sample");safe++;}else dry++;}
var movement=JsonDocument.Parse(File.ReadAllText(args[3])).RootElement;int motions=0,verticals=0;
foreach(var row in movement.GetProperty("rows").EnumerateArray()){
 var mode=Enum.Parse<NexusMode>(row[0].GetString()!);double f=N(row,1),speed=N(row,2),pedal=N(row,3),dt=N(row,5);
 double next=NexusMotion.Speed(speed,pedal,f,mode,row[4].GetBoolean(),dt);Near(next,N(row,6),"speed");Near(NexusMotion.Turn(next,pedal*.9,f,mode,dt),N(row,7),"turn");motions++;
}
foreach(var row in movement.GetProperty("vertical").EnumerateArray()){
 double y=N(row,0),v=N(row,1),lift=N(row,2),dt=N(row,3);var w=new WaterSample(.066,-30);
 double ez=NexusMotion.LiftVelocity(v,lift,dt);Near(ez,N(row,4),"lift speed");Near(NexusMotion.AirHeight(y,ez,1,dt,0,180),N(row,5),"air y");
 double b=NexusMotion.FloatVelocity(y,v,w.surface,1.25,dt);Near(b,N(row,6),"buoy");Near(NexusMotion.FloatHeight(y,b,w,dt),N(row,7),"float y");
 double d=NexusMotion.DiveVelocity(v,lift,dt);Near(d,N(row,8),"dive v");Near(NexusMotion.DiveHeight(y,d,w,dt),N(row,9),"dive y");verticals++;
}
// Validate annulus profile and closure independently.
for(int i=0;i<420;i++){var p=NexusMorph.RingVertex(i,.43,.23);Near(Math.Sqrt(p.x*p.x+p.y*p.y),i%4<2?2.43:2.0,"annulus radius");Near(Math.Abs(p.z),.23,"annulus depth");}
Console.WriteLine($"U07_SOURCE_PARITY_PASS frames={frames} node_poses={poses} weights={states} motion_samples={motions} vertical_samples={verticals} ring_vertices=420 wet_samples={grid.WetSamples} safe_cells={safe} dry_cells={dry}");
var assets=args[4];var files=Directory.GetFiles(Path.Combine(assets,"Scripts","U07"),"*.cs").Concat(new[]{Path.Combine(assets,"Editor","World159U07SceneBuilder.cs"),Path.Combine(assets,"Scripts","U05","World159U05Driving.cs"),Path.Combine(assets,"Scripts","U04","World159U04GaragePlayer.cs"),Path.Combine(assets,"Scripts","U06","World159U06Traffic.cs")});
int count=0;foreach(var file in files){var errors=CSharpSyntaxTree.ParseText(File.ReadAllText(file),path:file).GetDiagnostics().Where(x=>x.Severity==DiagnosticSeverity.Error).ToArray();if(errors.Length>0)throw new Exception(string.Join("\n",errors.Select(x=>x.ToString())));count++;}
Console.WriteLine($"U07_CSHARP_SYNTAX_PASS scripts={count}; not Unity API compilation or Play Mode.");
