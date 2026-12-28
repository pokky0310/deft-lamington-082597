using System;
using System.Collections.Generic;

namespace World159.U13 {
 [Serializable] public sealed class SourceRegion {public string id;public double x,z;}
 [Serializable] public sealed class SourceRegions {public string schema,source;public SourceRegion[] regions;}
 public readonly struct EnvPoint {
    public readonly double x,y,z;
    public EnvPoint(double x,double y,double z){this.x=x;this.y=y;this.z=z;}
 }
 public sealed class EnvironmentClock {
    static readonly string[] AreaIds={"neo-central","blue-coast","abyss-9","red-wasteland","sky-archipelago","verdant-range"};
    static readonly string[] RegionNames={"city","blue","abyss","red","sky","forest"};
    static readonly string[] RegionWeather={"rain","storm","deep","sand","cloud","fog"};
    static readonly string[] Times={"dawn","day","dusk","night"};
    readonly SourceRegion[] regions=new SourceRegion[6];
    public double Seconds{get;private set;} public double Phase{get;private set;}
    double lastStorm;
    public EnvironmentClock(SourceRegions source){
        if(source==null||source.schema!="W159_U13_REGIONS_1"||source.regions==null||source.regions.Length!=6)throw new ArgumentException("Source region inventory mismatch");
        for(int i=0;i<6;i++){foreach(var r in source.regions)if(r!=null&&r.id==AreaIds[i]){if(regions[i]!=null||!Finite(r.x)||!Finite(r.z))throw new ArgumentException("Invalid region");regions[i]=r;}if(regions[i]==null)throw new ArgumentException("Missing "+AreaIds[i]);}
    }
    static bool Finite(double n)=>!double.IsNaN(n)&&!double.IsInfinity(n);
    static double Hypot(double x,double z)=>Math.Sqrt(x*x+z*z);
    public SourceRegion City=>regions[0];
    public EnvSnapshot Tick(double dt,EnvPoint p,string mode,string quality,string requestedWeather,string requestedTime,string effects,string camera,double speed,bool firstPerson){
        if(dt<0||!Finite(dt))throw new ArgumentOutOfRangeException(nameof(dt));
        Seconds+=dt;Phase=(Phase+dt/210)%1;
        int region=0;double nearest=double.PositiveInfinity;
        for(int i=0;i<regions.Length;i++){
            var r=regions[i];double d=Hypot(p.x-r.x,p.z-r.z)+(i==4&&p.y<60?370:0);
            if(d<nearest){nearest=d;region=i;}
        }
        if(mode=="dive")region=2;
        string time=requestedTime=="clock"?Times[(int)Math.Floor(Phase*4)]:requestedTime;
        double arc=requestedTime=="clock"?Phase*2*Math.PI:time=="dawn"?.26:time=="dusk"?2.84:time=="night"?4.7:1.25;
        var sun=new EnvPoint(p.x+Math.Cos(arc)*900,Math.Max(40,Math.Sin(arc)*430),p.z-860);
        var moon=new EnvPoint(p.x-Math.Cos(arc)*810,Math.Max(90,-Math.Sin(arc)*380),p.z-930);
        bool moonVisible=time=="night"&&mode!="dive";
        string weather=requestedWeather=="off"?"clear":mode=="dive"?"deep":requestedWeather=="region"?(nearest<360?RegionWeather[region]:"clear"):requestedWeather;
        double multiplier=(effects=="off"?0:effects=="low"?.36:effects=="medium"?.68:1)*(quality=="low"?.55:quality=="high"?1:.78);
        bool wet=weather=="rain"||weather=="storm";
        int count=(int)Math.Floor((wet?420:weather=="deep"?260:weather=="sand"?310:weather=="cloud"?115:0)*multiplier);
        bool thunder=weather=="storm"&&Seconds-lastStorm>8.2;
        if(thunder)lastStorm=Seconds;
        bool flash=weather=="storm"&&Seconds-lastStorm<.12&&lastStorm>0;
        int tint=weather=="sand"?0xb48a5d:weather=="fog"?0xa6bdba:weather=="storm"?0x4d6477:weather=="rain"?0x829caf:weather=="cloud"?0xd0e1ea:weather=="deep"?0x103b50:0;
        double density=weather=="sand"?.008:weather=="fog"?.006:weather=="storm"?.004:weather=="rain"?.0028:weather=="cloud"?.003:0;
        double strength=camera=="weak"?.45:1, v=Math.Min(1,Math.Abs(speed)/52);
        double bob=camera=="off"||firstPerson?0:(mode=="land"?Math.Sin(Seconds*20)*.041*v:Math.Sin(Seconds*3)*.028*v)*strength;
        return new EnvSnapshot{time=time,weather=weather,region=RegionNames[region],count=count,rain=wet&&count>0,moon=moonVisible,lamps=moonVisible&&Hypot(p.x-City.x,p.z-City.z)<1220,sun=sun,moonPosition=moon,tint=tint,fogDensity=density,flash=flash,thunder=thunder,bob=bob,airAim=mode=="air"&&v>.025&&camera!="off"&&!firstPerson};
    }
    public EnvPoint Rain(int i){double y=((i*1.713-Seconds*19)%20+20)%20;return new EnvPoint(Math.Sin(i*5.37)*28+(20-y)*.15,y-8,Math.Cos(i*2.93)*28);}
    public EnvPoint Particle(int i,string weather)=>new EnvPoint((i*17.31+Seconds*(weather=="sand"?10:1))%46-23,Math.Sin(i*2.3+Seconds*.28)*8,Math.Cos(i*3.2)*23);
 }
 public struct EnvSnapshot {
    public string time,weather,region;
    public EnvPoint sun,moonPosition;
    public int count,tint;public bool rain,moon,lamps,flash,thunder,airAim;
    public double fogDensity,bob;
 }
 [Serializable] public sealed class NeoFrame {public double elapsed,x,y,z,yaw,speed;}
 [Serializable] public sealed class NeoBest {
    public int version=1;public string course="neo-loop-v1",vehicle;public double seconds;public int rateHz=10;public NeoFrame[] frames;
    static bool Finite(double n)=>!double.IsNaN(n)&&!double.IsInfinity(n);
    public bool Valid(){if(version!=1||course!="neo-loop-v1"||!Finite(seconds)||seconds<=0||frames==null||frames.Length>12000)return false;
        foreach(var f in frames)if(f==null||!Finite(f.elapsed)||!Finite(f.x)||!Finite(f.y)||!Finite(f.z)||!Finite(f.yaw)||!Finite(f.speed))return false;
        return true;
    }
 }
 // Source time attack is a separate course from the nine U08 activities.
 public sealed class NeoTimeAttack {
    static readonly EnvPoint[] Gates={new EnvPoint(1034,3.3,-298.5),new EnvPoint(1034,3.3,-128.5),new EnvPoint(1125,3.3,-128.5),new EnvPoint(1125,3.3,-298.5)};
    readonly List<NeoFrame> frames=new List<NeoFrame>(1024);
    public bool Armed{get;private set;}public bool Active{get;private set;}public int Index{get;private set;}
    public double Elapsed{get;private set;} public double? Last{get;private set;} public NeoBest Best{get;private set;}
    public EnvPoint Goal=>Gates[Index%4];
    public int SampleCount=>frames.Count;
    bool previous;EnvPoint prev;double sampleClock;
    public NeoTimeAttack(NeoBest best=null){Best=best!=null&&best.Valid()?best:null;}
    public void Arm(){Armed=!Armed;Active=false;Elapsed=0;Index=0;previous=false;frames.Clear();sampleClock=0;}
    public static bool Crossing(EnvPoint a,EnvPoint b,EnvPoint gate){
        double dx=b.x-a.x,dz=b.z-a.z,len=dx*dx+dz*dz;
        double t=len>0?Math.Max(0,Math.Min(1,((gate.x-a.x)*dx+(gate.z-a.z)*dz)/len)):0;
        double x=a.x+dx*t-gate.x,z=a.z+dz*t-gate.z;return x*x+z*z<=121;
    }
    public bool Tick(double dt,EnvPoint p,string mode,bool transitioning,bool hidden,string vehicle,double yaw,double speed){
        if(!Armed)return false;
        if(hidden){previous=false;return false;}
        if(Active)Elapsed+=dt;
        double dx=p.x-prev.x,dz=p.z-prev.z;
        if(mode=="land"&&!transitioning&&previous&&dx*dx+dz*dz<16&&Crossing(prev,p,Goal)){
            if(!Active){Active=true;Elapsed=0;Index=1;frames.Clear();sampleClock=0;}
            else if(++Index==Gates.Length+1){
                Last=Elapsed;Active=false;Armed=false;
                if(Best!=null&&!Best.Valid())Best=null;
                if(Best==null||Last.Value<Best.seconds)Best=new NeoBest{vehicle=vehicle,seconds=Last.Value,frames=frames.ToArray()};
                return true;
            }
        }
        previous=true;prev=p;
        if(Active&&(sampleClock+=dt)>=.1&&frames.Count<12000){sampleClock-=.1;frames.Add(new NeoFrame{elapsed=Elapsed,x=p.x,y=p.y,z=p.z,yaw=yaw,speed=speed});}
        return false;
    }
 }
}
