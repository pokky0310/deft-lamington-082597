using System.Text.Json;
using Microsoft.CodeAnalysis;
using Microsoft.CodeAnalysis.CSharp;
using World159.U05;
static void Equal(double a,double b,string label){if(Math.Abs(a-b)>1e-8||!double.IsFinite(a))throw new Exception($"{label}: {a} != {b}");}
static double N(JsonElement x,int i)=>x[i].GetDouble();
static bool B(JsonElement x,int i)=>x[i].GetBoolean();
var root=JsonDocument.Parse(File.ReadAllText(args[0])).RootElement;int speed=0,turn=0,frames=0,path=0,pedal=0;
foreach(var r in root.GetProperty("speeds").EnumerateArray()){Equal(DrivingRules.Speed(N(r,0),N(r,1),B(r,2),N(r,3),B(r,4)),N(r,5),"speed");speed++;}
foreach(var r in root.GetProperty("turns").EnumerateArray()){Equal(DrivingRules.YawDelta(N(r,0),N(r,1),N(r,2),B(r,3)),N(r,4),"yaw");turn++;}
foreach(var r in root.GetProperty("pedals").EnumerateArray()){Equal(DrivingRules.Pedal(N(r,0)),N(r,1),"pedal");pedal++;}
foreach(var t in root.GetProperty("traces").EnumerateArray()){double dt=1.0/t.GetProperty("rate").GetInt32(),s=0,yaw=-Math.PI/2;var pos=new SourcePoint(0,0,0);bool basement=t.GetProperty("b").GetBoolean();foreach(var r in t.GetProperty("frames").EnumerateArray()){
 s=DrivingRules.Speed(s,N(r,0),B(r,1),dt,basement);yaw+=DrivingRules.YawDelta(s,N(r,2),dt,basement);pos=DrivingRules.Advance(pos,s,yaw,dt);
 Equal(s,N(r,3),"trace speed");Equal(yaw,N(r,4),"trace yaw");Equal(pos.X,N(r,5),"trace X");Equal(pos.Z,N(r,6),"trace Z");frames++;
}}
var points=DrivingRules.LinkPoints(new SourcePoint(7.8,0,67.96));int p=0;foreach(var r in root.GetProperty("points").EnumerateArray()){Equal(points[p].X,N(r,0),"point x");Equal(points[p].Y,N(r,1),"point y");Equal(points[p++].Z,N(r,2),"point z");}
foreach(var r in root.GetProperty("paths").EnumerateArray()){var w=DrivingRules.LinkProgress(r.GetProperty("age").GetDouble(),r.GetProperty("inbound").GetBoolean());Equal(w,r.GetProperty("fraction").GetDouble(),"transfer progress");var a=DrivingRules.Path(points,w);var q=r.GetProperty("point");Equal(a.X,N(q,0),"path x");Equal(a.Y,N(q,1),"path y");Equal(a.Z,N(q,2),"path z");path++;}
if(!DrivingRules.CanMount(3,true,false,false,0)||DrivingRules.CanMount(3.001,true,false,false,0)||DrivingRules.CanMount(1,true,true,false,0)||DrivingRules.CanExit(.3)||!DrivingRules.CanExit(.299))throw new Exception("mount/exit gate");
Equal(DrivingRules.LiftLevel(0,false),-5.976,"lift lower");Equal(DrivingRules.LiftLevel(4.5,false),.13,"lift upper");
Console.WriteLine($"U05_DRIVING_PARITY_PASS speed={speed} steer={turn} pedal={pedal} trajectory_frames={frames} transfer_frames={path}; pure C#; not Unity execution");
if(args.Length>1){var dir=args[1];var files=Directory.GetFiles(Path.Combine(dir,"Scripts","U05"),"*.cs").Concat(Directory.GetFiles(Path.Combine(dir,"Editor"),"World159U05*.cs")).Concat(new[]{Path.Combine(dir,"Scripts","U04","World159U04GaragePlayer.cs"),Path.Combine(dir,"Editor","World159U04SceneBuilder.cs")}).ToArray();foreach(var file in files){var tree=CSharpSyntaxTree.ParseText(File.ReadAllText(file),path:file);var errors=tree.GetDiagnostics().Where(x=>x.Severity==DiagnosticSeverity.Error).ToArray();if(errors.Length>0)throw new Exception(string.Join("\n",errors.Select(x=>x.ToString())));}Console.WriteLine($"U05_CSHARP_SYNTAX_PASS {files.Length} scripts; not Unity API compilation");}
