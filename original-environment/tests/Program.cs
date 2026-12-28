using System;
using System.IO;
using System.Text.Json;
using World159.U13;
static class Program {
 static void Require(bool ok,string name){if(!ok)throw new Exception(name);}
 static double Num(JsonElement j,string key)=>j.GetProperty(key).GetDouble();
 static string Str(JsonElement j,string key)=>j.GetProperty(key).GetString();
 static bool Bool(JsonElement j,string key)=>j.GetProperty(key).GetBoolean();
 static void Near(double a,double b,string name,double tol=1e-7){Require(Math.Abs(a-b)<=tol,$"{name}: {a:R} != {b:R}");}
 static void Point(EnvPoint p,JsonElement j,string name){Near(p.x,Num(j,"x"),name+" x");Near(p.y,Num(j,"y"),name+" y");Near(p.z,Num(j,"z"),name+" z");}
 static void Main(){
    var j=JsonDocument.Parse(File.ReadAllText("original-environment/tests/oracle.json")).RootElement;
    var regions=JsonSerializer.Deserialize<SourceRegions>(File.ReadAllText("unity/Assets/Resources/World159/U13/regions.json"),new JsonSerializerOptions{IncludeFields=true});
    var c=new EnvironmentClock(regions);int i=0;
    foreach(var row in j.GetProperty("cases").EnumerateArray()){
      var p=row.GetProperty("input");var e=row.GetProperty("expected");
      var s=c.Tick(Num(p,"dt"),new EnvPoint(Num(p,"x"),Num(p,"y"),Num(p,"z")),Str(p,"mode"),Str(p,"quality"),Str(p,"weather"),Str(p,"time"),Str(p,"effects"),Str(p,"camera"),Num(p,"speed"),false);
      string tag="weather "+i++;
      Require(s.time==Str(e,"time")&&s.weather==Str(e,"weather")&&s.region==Str(e,"region"),tag+" time/weather/region");
      Require(s.count==e.GetProperty("count").GetInt32()&&s.rain==Bool(e,"rain")&&s.moon==Bool(e,"moon")&&s.lamps==Bool(e,"lamps"),tag+" effects/moon/lamps");
      Near(s.bob,Num(e,"bob"),tag+" bob");Near(s.fogDensity,Num(e,"fogDensity"),tag+" fog");Point(s.sun,e.GetProperty("sun"),tag+" sun");Point(s.moonPosition,e.GetProperty("moonPosition"),tag+" moon");
      if(e.TryGetProperty("particle",out var point)){var v=s.rain?c.Rain(0):c.Particle(0,s.weather);Near(v.x,point[0].GetDouble(),tag+" particle x",5e-6);Near(v.y,point[1].GetDouble(),tag+" particle y",5e-6);Near(v.z,point[2].GetDouble(),tag+" particle z",5e-6);}
    }
    Console.WriteLine("PASS weather/region/time/source particles/sky positions/camera bob: "+i+" original JS oracle cases");
    var r=new NeoTimeAttack();r.Arm();int n=0;
    foreach(var row in j.GetProperty("trace").EnumerateArray()){
      r.Tick(Num(row,"dt"),new EnvPoint(Num(row,"x"),2,Num(row,"z")),Str(row,"mode"),Bool(row,"transition"),Bool(row,"hidden"),"nexus01",.13,20);
      var e=row.GetProperty("expected");string tag="race "+n++;
      Require(r.Armed==Bool(e,"armed")&&r.Active==Bool(e,"active")&&r.Index==e.GetProperty("index").GetInt32(),tag+" state");Near(r.Elapsed,Num(e,"elapsed"),tag+" elapsed");
      if(e.GetProperty("last").ValueKind==JsonValueKind.Null)Require(!r.Last.HasValue,tag+" last");else Near(r.Last.Value,Num(e,"last"),tag+" last");
      if(e.GetProperty("best").ValueKind==JsonValueKind.Null)Require(r.Best==null,tag+" best");
      else{Near(r.Best.seconds,Num(e,"best"),tag+" best");Require(r.Best.frames.Length==e.GetProperty("samples").GetInt32(),tag+" samples");}
    }
    Require(!r.Armed&&r.Best.Valid(),"valid lap best");
    var bad=new NeoBest{seconds=double.NaN,frames=Array.Empty<NeoFrame>()};Require(new NeoTimeAttack(bad).Best==null,"invalid save rejected");
    var saved=new NeoTimeAttack(r.Best);saved.Arm();saved.Arm();Require(!saved.Armed&&saved.Best.Valid(),"cancel preserves saved best");
    Console.WriteLine($"PASS NEO four-gate lap including return, {n} original JS trace steps, best={r.Best.seconds:F2}s, {r.Best.frames.Length} saved samples");
    Console.WriteLine("WORLD159_U13_CORE_QA_PASS (original JS vs native C# rules; not Unity rendering or iPhone)");
 }
}
