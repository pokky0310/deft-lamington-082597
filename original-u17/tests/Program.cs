using System;
using System.IO;
using System.Linq;
using System.Text;
using System.Diagnostics;
using System.Collections.Generic;
using World159;
static class Program {
 static void Check(bool v,string name){if(!v)throw new Exception(name);}
 static byte[] Data(int nv,int frames){
  using var stream=new MemoryStream();using var w=new BinaryWriter(stream,Encoding.UTF8,true);
  w.Write(Encoding.ASCII.GetBytes("W159A001"));w.Write(nv);w.Write(6);w.Write(6);w.Write(7);
  for(int i=0;i<6;i++)w.Write(i);for(int i=0;i<12;i++)w.Write((float)i/12);for(int i=0;i<6;i++)w.Write(i);
  foreach(string clip in new[]{"idle","start","walk","run","bike","mount","jump"}){
   byte[] name=Encoding.UTF8.GetBytes(clip);w.Write((ushort)name.Length);w.Write(name);w.Write(frames);w.Write(15f);
   for(int i=0;i<3;i++)w.Write(-1f);for(int i=0;i<3;i++)w.Write(.0001f);
   for(int j=0;j<checked(nv*3*frames);j++)w.Write((ushort)(j*31+137));
  }w.Flush();return stream.ToArray();
 }
 sealed class ShortStream:MemoryStream {
  public ShortStream(byte[] b):base(b,false){}
  public override int Read(byte[] b,int o,int n)=>base.Read(b,o,Math.Min(n,31));
  public override int Read(Span<byte> b)=>base.Read(b[..Math.Min(b.Length,31)]);
 }
 static World159Data.Avatar Fast(byte[] b)=>World159Data.ReadAvatar(new MemoryStream(b,false));
 static World159Baseline.World159Data.Avatar Slow(byte[] b)=>World159Baseline.World159Data.ReadAvatar(new MemoryStream(b,false));
 static void Compare(byte[] b,bool fragmented){
  var old=Slow(b);var a=fragmented?World159Data.ReadAvatar(new ShortStream(b)):Fast(b);
  Check(a.Vertices==old.Vertices&&a.Map.SequenceEqual(old.Map)&&a.UV.SequenceEqual(old.UV)&&a.Indices.SequenceEqual(old.Indices),"exact structural data");
  foreach(var (name,c) in a.Clips){var d=old.Clips[name];Check(c.Frames==d.Frames&&c.Samples.SequenceEqual(d.Samples)&&c.Min.SequenceEqual(d.Min)&&c.Step.SequenceEqual(d.Step),"exact samples "+name);
   var x=new float[a.Vertices*3];var y=new float[a.Vertices*3];c.Sample(.37f,true,x);d.Sample(.37f,true,y);Check(x.SequenceEqual(y),"bit-exact sampled pose "+name);}
 }
 static void Reject(byte[] b){try{Fast(b);throw new Exception("invalid accepted");}catch(InvalidDataException){}}
 static double Bench(Func<int> f){var values=new List<double>();for(int i=0;i<5;i++){GC.Collect();var w=Stopwatch.StartNew();Check(f()>0,"parser output");w.Stop();values.Add(w.Elapsed.TotalMilliseconds);}values.Sort();return values[2];}
 static void RenderSeries(){
  var s=new World159.U17.RenderSampleSeries(61);
  Check(s.AverageFps==0&&s.Percentile(.95)==0,"empty");
  Check(!s.Start(double.NaN,0)&&s.Start(1,100),"valid clock start");
  Check(!s.Add(1.01,100)&&!s.Add(.99,101)&&!s.Add(double.PositiveInfinity,101),"ignore stale/nonfinite callbacks");
  for(int i=1;i<=60;i++)Check(s.Add(1+i/60.0,100+i),"unique rendered frame");
  Check(Math.Abs(s.AverageFps-60)<1e-8&&Math.Abs(s.Percentile(.95)-1000/60.0)<1e-8,"60 fps reference");
  Check(s.Add(2.2,161)&&s.Full&&Math.Abs(s.Percentile(1)-200)<1e-7,"real stall");
  Check(!s.Add(2.3,162)&&s.Count==61&&Math.Abs(s.AverageFps-61/1.2)<1e-8,"capacity and elapsed");
  Check(s.Start(4,200)&&s.Count==0&&s.Elapsed==0,"restart");
  Console.WriteLine("U17_RENDER_SAMPLE_QA_PASS unique rendered timestamps, stalls and elapsed FPS");
 }
 static void Main(string[] args){
  RenderSeries();
  var b=Data(4096,61);Compare(b,false);Compare(Data(11,5),true);Reject(b[..^1]);Reject(b.Concat(new byte[]{0}).ToArray());
  b[0]=0;Reject(b);b[0]=(byte)'W';
  Fast(b);Slow(b);
  double old=Bench(()=>Slow(b).Clips.Count),fast=Bench(()=>Fast(b).Clips.Count);
  Console.WriteLine($"U17_DATA_QA_PASS exact sample data and pose; bytes={b.Length}; baseline median={old:F3}ms bulk median={fast:F3}ms (standalone .NET synthetic decoder, not Unity/iPhone)");
  foreach(string file in args){var real=File.ReadAllBytes(file);Compare(real,false);Console.WriteLine($"U17_REAL_AVATAR_DATA_PASS {Path.GetFileName(file)} bytes={real.Length}");}
 }
}
