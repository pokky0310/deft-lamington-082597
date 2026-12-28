using System.Text.Json;
using Microsoft.CodeAnalysis;
using Microsoft.CodeAnalysis.CSharp;
using World159.U08;
using World159.U06;
using World159.U07;
static void Near(double a,double b,string label){if(!double.IsFinite(a)||Math.Abs(a-b)>2e-8)throw new Exception($"{label}: {a:R} != {b:R}");}
static double Num(JsonElement a,string k)=>a.GetProperty(k).GetDouble();
static string Str(JsonElement a,string k)=>a.GetProperty(k).GetString()!;
static void Check(bool b,string label){if(!b)throw new Exception(label);}
var assets=args[0];var o=new JsonSerializerOptions{IncludeFields=true};
string Res(string f)=>Path.Combine(assets,"Resources","World159",f);
var d=JsonSerializer.Deserialize<ActivityData>(File.ReadAllText(Res("U08/activities.json")),o)!;d.Validate();
var air=new AircraftRoutes(d.airport);var grid=new World159WaterGrid(File.ReadAllBytes(Res("U07/water-grid.bytes")));
using var oracleFile=File.OpenRead(args[1]);using var oracleStream=new System.IO.Compression.GZipStream(oracleFile,System.IO.Compression.CompressionMode.Decompress);var oracle=JsonDocument.Parse(oracleStream).RootElement;
int planes=0,ships=0,wet=0;
foreach(var row in oracle.GetProperty("planes").EnumerateArray()){
 var p=air.Plane(row[0].GetInt32(),row[1].GetDouble());
 Near(p.x,row[2].GetDouble(),"air x");Near(p.y,row[3].GetDouble(),"air y");Near(p.z,row[4].GetDouble(),"air z");Near(p.yaw,row[5].GetDouble(),"air yaw");Near(p.bank,row[6].GetDouble(),"air bank");Check(p.phase==row[7].GetString(),"air phase");planes++;
}
foreach(var row in oracle.GetProperty("ships").EnumerateArray()){
 var p=AircraftRoutes.Ship(d.routes.Single(x=>x.id==row[0].GetInt32()),row[1].GetDouble(),d.shipSurface);
 Near(p.x,row[2].GetDouble(),"ship x");Near(p.y,row[3].GetDouble(),"ship y");Near(p.z,row[4].GetDouble(),"ship z");Near(p.yaw,row[5].GetDouble(),"ship yaw");
 if(grid.Sample(p.x,p.z,out var w)&&w.Depth>=4){Near(p.y,w.surface+.28,"ship captured water");wet++;}ships++;
}
Check(planes==252&&ships==966&&wet==966,$"source pose / water sample counts {planes}/{ships}/{wet}");
var cases=JsonDocument.Parse(File.ReadAllText(args[2])).RootElement;var run=new ActivityRun();int steps=0,completions=0;
foreach(var row in cases.GetProperty("records").EnumerateArray()){
 string id=Str(row,"id");
 if(Str(row,"action")=="start"){run.Start(d.catalog.Single(x=>x.id==id));continue;}
 if(run.Tick(Num(row,"dt"),Str(row,"mode"),Num(row,"x"),Num(row,"y"),Num(row,"z")))completions++;
 int expected=row.GetProperty("index").GetInt32();
 Check((run.Route==null?-1:run.Index)==expected,"activity index "+id);
 if(expected>=0){Near(run.Elapsed,Num(row,"elapsed"),"activity elapsed");Check(run.Started==row.GetProperty("started").GetBoolean(),"activity started");}
 var result=row.GetProperty("result");
 if(result.ValueKind==JsonValueKind.Null)Check(!run.Results.ContainsKey(id),"unexpected activity result");
 else{var r=run.Results[id];Near(r.best,Num(result,"best"),"best");Check(r.completed==result.GetProperty("completed").GetInt32()&&r.reward==result.GetProperty("reward").GetInt32(),"completion/reward");}
 steps++;
}
Check(completions==18&&run.Results.Count==9,"completed source activities");
var restored=new ActivityRun();restored.Restore(JsonSerializer.Deserialize<ActivitySave>(JsonSerializer.Serialize(run.Save(),o),o),d.catalog);
Check(restored.Results.Count==9&&restored.Results.Values.Sum(x=>x.reward)==2*d.catalog.Sum(x=>x.reward),"persisted results");
var traffic=JsonSerializer.Deserialize<TrafficData>(File.ReadAllText(Res("U06/traffic.json")),o)!;
var setup=cases.GetProperty("setup");var sim=new TrafficSimulation(traffic,3);sim.AdvanceClock(Num(setup,"time"));
foreach(var c in setup.GetProperty("cars").EnumerateArray()){
 var a=sim.cars.Single(x=>x.id==c.GetProperty("id").GetInt32());var pose=c.GetProperty("pose");a.pose=new Pose(Num(pose,"x"),Num(pose,"z"));
}
var police=new PoliceRules();police.Enable(true);int checks=0;
foreach(var r in cases.GetProperty("caseRows").EnumerateArray()){
 int raise=r.GetProperty("raise").GetInt32();if(raise>0)police.Raise(raise);
 police.Tick(Num(r,"dt"),Str(r,"mode")=="land",new Pose(Num(r,"x"),Num(r,"z"),Num(r,"yaw")),Num(r,"speed"),sim);
 Check(police.Level==r.GetProperty("level").GetInt32()&&police.TargetId==r.GetProperty("target").GetInt32(),$"police step {checks}: {police.Level}/{police.TargetId} vs {r.GetProperty("level")}/{r.GetProperty("target")}");
 Check(sim.PoliceTargetId==police.TargetId,"police target link");checks++;
}
police.Enable(false);police.Tick(.2,true,new Pose(0,0),40,sim);Check(sim.PoliceTargetId==-1&&police.Level==0,"disabled police");
var mesh=JsonDocument.Parse(File.ReadAllText(Res("U08/vehicle-meshes.json"))).RootElement.GetProperty("meshes");
int vertices=0,triangles=0;
foreach(var m in mesh.EnumerateArray()){int n=m.GetProperty("positions").GetArrayLength()/3,i=m.GetProperty("indices").GetArrayLength();Check(m.GetProperty("normals").GetArrayLength()==n*3&&m.GetProperty("uv").GetArrayLength()==n*2&&i%3==0,"source mesh buffers");foreach(var ix in m.GetProperty("indices").EnumerateArray())Check(ix.GetInt32()>=0&&ix.GetInt32()<n,"mesh index");vertices+=n;triangles+=i/3;}
Check(vertices==482&&triangles==706,"source mesh inventory");
Console.WriteLine($"U08_SOURCE_PARITY_PASS aircraft={planes} ships={ships} original_water={wet} activity_steps={steps} completions={completions} police_steps={checks} source_mesh_vertices={vertices} source_mesh_triangles={triangles}");
var paths=Directory.GetFiles(Path.Combine(assets,"Scripts","U08"),"*.cs").Concat(new[]{"Editor/World159U08SceneBuilder.cs","Scripts/U04/World159U04GaragePlayer.cs","Scripts/U05/World159U05Driving.cs","Scripts/U06/World159U06Traffic.cs","Scripts/U06/World159TrafficRules.cs","Scripts/U06/World159U06Map.cs","Scripts/U07/World159U07Vehicle.cs"}.Select(x=>Path.Combine(assets,x)));
int count=0;foreach(var path in paths){var errors=CSharpSyntaxTree.ParseText(File.ReadAllText(path),path:path).GetDiagnostics().Where(x=>x.Severity==DiagnosticSeverity.Error).ToArray();if(errors.Length>0)throw new Exception(string.Join("\n",errors.Select(x=>x.ToString())));count++;}
Console.WriteLine($"U08_CSHARP_SYNTAX_PASS scripts={count}; not Unity API compilation or Play Mode.");
