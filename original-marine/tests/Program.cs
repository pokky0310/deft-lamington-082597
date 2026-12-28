using System.IO.Compression;
using System.Text.Json;
using Microsoft.CodeAnalysis;
using Microsoft.CodeAnalysis.CSharp;
using World159.U09;
static void Check(bool good,string what){if(!good)throw new Exception(what);}
static double N(JsonElement r,string k)=>r.GetProperty(k).GetDouble();
static int I(JsonElement r,string k)=>r.GetProperty(k).GetInt32();
static void Near(double x,double y,string k){Check(Math.Abs(x-y)<1e-7,$"{k}: {x:R} != {y:R}");}
string assets=args[0],res=Path.Combine(assets,"Resources","World159","U09");
var cfg=JsonSerializer.Deserialize<MarineConfig>(File.ReadAllText(Path.Combine(res,"marine-config.json")),new JsonSerializerOptions{IncludeFields=true})!;
cfg.Validate();
var grid=new MarineGrid(cfg.waterParts.Select(p=>File.ReadAllBytes(Path.Combine(res,p+".bytes"))).ToArray());
Check(grid.Counts.SequenceEqual(cfg.counts)&&grid.Counts.Sum()==1175252,"water inventory");
using var source=new GZipStream(File.OpenRead(args[1]),CompressionMode.Decompress);
var oracle=JsonDocument.Parse(source).RootElement;
var model=new FishModel(grid,cfg);var sampler=new FishSampler(grid,model);
int count=0,cases=0,probes=0,wet=0;var kinds=new HashSet<int>();
foreach(var q in oracle.GetProperty("tests").EnumerateArray()){
 var p=q.GetProperty("player");var got=sampler.Sample(new FishPlayer(N(p,"x"),N(p,"y"),N(p,"z")),q.GetProperty("enabled").GetBoolean(),I(q,"budget"),N(q,"t"));
 var expected=q.GetProperty("items");var stats=q.GetProperty("stats");
 Check(got.Count==expected.GetArrayLength(),$"fish count case {cases}: {got.Count} != {expected.GetArrayLength()}");
 Check(sampler.Active==stats.GetProperty("active").GetBoolean()&&sampler.Cells==I(stats,"cells")&&sampler.Seeds==I(stats,"seeds")&&sampler.Checks==I(stats,"schoolWaterChecks"),$"source fish cache stats case {cases}");
 int j=0;
 foreach(var row in expected.EnumerateArray()){
  var f=got[j++];var seed=row.GetProperty("seed");var pose=row.GetProperty("p");
  Check(f.seed.group==I(seed,"group")&&f.seed.type==I(seed,"type")&&f.p.type==I(pose,"type"),"fish identity/type "+count);
  Near(f.seed.x,N(seed,"x"),"seed x");Near(f.seed.z,N(seed,"z"),"seed z");Near(f.seed.phase,N(seed,"phase"),"seed phase");Near(f.seed.@base,N(seed,"base"),"seed base");
  Near(f.p.x,N(pose,"x"),"pose x");Near(f.p.y,N(pose,"y"),"pose y");Near(f.p.z,N(pose,"z"),"pose z");Near(f.p.yaw,N(pose,"yaw"),"yaw");Near(f.p.bottom,N(pose,"bottom"),"bottom");Near(f.p.avoidance,N(pose,"avoidance"),"avoidance");Near(f.fade,N(row,"fade"),"fade");
  kinds.Add(f.p.type);count++;
 }cases++;
}
foreach(var row in oracle.GetProperty("probes").EnumerateArray()){
 var expect=row.GetProperty("grid");bool present=grid.Sample(N(row,"x"),N(row,"z"),out var w);
 Check(present==(expect.ValueKind!=JsonValueKind.Null),"probe "+probes);if(present){int type=Array.IndexOf(new[]{"","river","lake","sea"},expect.GetProperty("kind").GetString());Check(w.kind==type,"water type");Near(w.depth,N(expect,"depth"),"depth");Near(w.surface,N(expect,"surface"),"surface");Near(w.Bottom,N(expect,"bottom"),"bottom");wet++;}probes++;
}
foreach(var r in oracle.GetProperty("outside").EnumerateArray())Check(!grid.Sample(N(r,"x"),N(r,"z"),out _),"outside domain");
int Type(int kind,double depth,int t)=>FishModel.Type(new FishSeed(0,0,0,0,t,.5),new MarineWater(kind,depth));
Check(Type(3,8,0)==0&&Type(3,18,2)==1&&Type(3,8,1)==2&&Type(3,18,1)==3&&Type(1,18,0)==4&&Type(2,18,2)==4&&Type(3,25,2)==5,"all six species classification");
MarineVisualRules.Atmosphere(0,out var r0,out var g0,out var b0,out var d0,out var t0);Near(r0,.044,"shallow r");Near(d0,.02,"shallow fog");Near(t0,.22,"surface tint");
MarineVisualRules.Atmosphere(50,out var r1,out var g1,out var b1,out var d1,out var t1);Near(r1,.014,"deep r");Near(g1,.061,"deep g");Near(b1,.108,"deep b");Near(d1,.054,"deep fog");Near(t1,0,"deep tint");
using var gz=new GZipStream(File.OpenRead(Path.Combine(res,"marine-meshes.bytes")),CompressionMode.Decompress);
var mesh=JsonDocument.Parse(gz).RootElement;var models=mesh.GetProperty("models");Check(models.GetArrayLength()==18,"models");
int v=0,tri=0,decor=0;
foreach(var a in models.EnumerateArray()){
 int n=a.GetProperty("positions").GetArrayLength()/3,ii=a.GetProperty("indices").GetArrayLength();
 Check(a.GetProperty("normals").GetArrayLength()==n*3&&ii%3==0,"mesh buffers");foreach(var ix in a.GetProperty("indices").EnumerateArray())Check(ix.GetInt32()>=0&&ix.GetInt32()<n,"mesh index");v+=n;tri+=ii/3;
}
var batches=mesh.GetProperty("batches");foreach(var a in batches.EnumerateArray()){Check(a.GetProperty("matrices").GetArrayLength()==I(a,"count")*16,"matrices");decor+=I(a,"count");}
Check(cases==48&&count==1040&&v==1939&&tri==2796&&decor==120&&batches.GetArrayLength()==14&&probes==257&&wet==77,"source inventory total");
Console.WriteLine($"U09_SOURCE_PARITY_PASS cases={cases} fish_poses={count} sampled_species={kinds.Count} all_species_classification=6 water_cells={grid.Counts.Sum()} water_probes={probes} wet={wet} meshes=18 vertices={v} triangles={tri} decorations={decor}");
string[] paths={"Scripts/U09/World159MarineRules.cs","Scripts/U09/World159U09Marine.cs","Editor/World159U09SceneBuilder.cs","Scripts/U04/World159U04GaragePlayer.cs","Scripts/U07/World159U07Vehicle.cs"};
foreach(var rel in paths){var path=Path.Combine(assets,rel);var errors=CSharpSyntaxTree.ParseText(File.ReadAllText(path),path:path).GetDiagnostics().Where(x=>x.Severity==DiagnosticSeverity.Error).ToArray();Check(errors.Length==0,string.Join("\n",errors.Select(x=>x.ToString())));}
Console.WriteLine($"U09_CSHARP_SYNTAX_PASS scripts={paths.Length}; not Unity API compilation / shader compilation / Play Mode.");
