using System;
using World159.U11;
using World159.U19;
class Program {
 static void Check(bool b,string name){if(!b)throw new Exception(name);}
 static void Test(float[] t,float x,int a,int b,float blend){World159ModeTimeline.Bracket(t,x,out int u,out int v,out float f);Check(a==u&&b==v&&Math.Abs(f-blend)<.0001,"Bracket "+x);}
 static void Reject(float[] a){try{World159ModeTimeline.Validate(a);throw new Exception("Accepted invalid track");}catch(ArgumentException){}}
 static void Main(){
  var t=new float[]{0,.25f,.5f,1,2,3.4f,4,6,10};World159ModeTimeline.Validate(t);
  Test(t,-1,0,0,0);Test(t,0,0,0,0);Test(t,.125f,0,1,.5f);Test(t,.25f,1,1,0);Test(t,.4f,1,2,.6f);Test(t,3.7f,5,6,.5f);Test(t,10,8,8,0);Test(t,100,8,8,0);
  Test(new float[]{10},0,0,0,0);Test(new float[]{10},20,0,0,0);
  Reject(new float[0]);Reject(new float[]{0,0});Reject(new float[]{1,0});Reject(new float[]{float.NaN});Reject(new float[]{float.PositiveInfinity});Reject(new float[]{-1});
  Check(World159ModeTimeline.VisibleFrame(1,2,.499f)==1&&World159ModeTimeline.VisibleFrame(1,2,.5f)==2,"Visibility boundary");
  var rng=new Random(159);int samples=0;
  for(int k=0;k<500;k++){var x=new float[32];for(int i=1;i<x.Length;i++)x[i]=x[i-1]+(float)rng.NextDouble()+.001f;World159ModeTimeline.Validate(x);for(int j=0;j<100;j++){float at=(float)rng.NextDouble()*x[x.Length-1];World159ModeTimeline.Bracket(x,at,out int a,out int b,out float f);Check(a>=0&&b<x.Length&&a<=b&&b-a<=1&&f>=0&&f<=1,"bracket bounds");Check(Math.Abs(x[a]+(x[b]-x[a])*f-at)<.00002f,"reconstruction");samples++;}}
  Console.WriteLine("U11_TIMELINE_PASS "+samples+" randomized bracket samples; source visual timeline only");
  var preview=new World159PreviewClock();
  preview.Select("land",0);Check(!preview.Playing&&preview.Time==0,"land still");
  preview.Select("air",10);Check(preview.Playing&&preview.Advance(.25f)&&preview.Time==.25f,"air playback");
  preview.Toggle();Check(!preview.Playing&&!preview.Advance(5)&&preview.Time==.25f,"pause");
  preview.Seek(.75f);Check(preview.Time==7.5f&&!preview.Playing,"seek");
  preview.Toggle();Check(preview.Advance(8)&&preview.Time==10&&!preview.Playing,"clamp and stop");
  preview.Toggle();Check(preview.Time==0&&preview.Playing,"replay");
  preview.Select("sea",6);Check(preview.Track=="sea"&&preview.Time==0&&preview.Playing,"independent source track");
  Check(!preview.Advance(float.NaN)&&!preview.Advance(-1)&&!preview.Advance(float.PositiveInfinity),"invalid step ignored");
  preview.Seek(2);Check(preview.Time==6&&!preview.Playing,"seek clamped");
  preview.Select("land-return-sea",10,false);Check(preview.Track=="land-return-sea"&&!preview.Playing,"explicit recorded return");
  int clockChecks=0;
  for(int i=0;i<1000;i++){
   float d=(float)rng.NextDouble()*20, f=(float)rng.NextDouble()*3-1;
   preview.Select("dive",d);preview.Seek(f);
   Check(preview.Time>=0&&preview.Time<=d&&!preview.Playing,"seek bounded");
   preview.Toggle();for(int j=0;j<10;j++)preview.Advance((float)rng.NextDouble()*5);
   Check(preview.Time>=0&&preview.Time<=d,"playback bounded");clockChecks++;
  }
  Console.WriteLine("U19_PREVIEW_CLOCK_PASS "+clockChecks+" randomized control sequences; no Unity runtime claim");
 }
}
