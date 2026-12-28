using System;
using System.Collections.Generic;
using World159.U06;
namespace World159.U08 {
    [Serializable] public sealed class Airport {public double x,z;public double[] runways,threshold;}
    [Serializable] public sealed class ShipRoute {public int id;public double x,z,len;}
    [Serializable] public sealed class ActivityPoint {public double x,z,r,y;public bool hasAltitude;}
    [Serializable] public sealed class ActivityRoute {public string id,name,kind,mode;public int reward;public ActivityPoint[] points;}
    [Serializable] public sealed class ActivityCounts {public int planes,ships;}
    [Serializable] public sealed class ActivityData {
        public string schema,sourceHash;public Airport airport;public ShipRoute[] routes;public ActivityRoute[] catalog;public ActivityCounts counts;public double shipSurface;
        public void Validate(){
            if(schema!="W159_U08_ACTIVITY_1"||sourceHash!="e1fb33e76d75ce7ba2bf41104de4fa77877edb84bfa6a2435ef16e1356d912a4"||airport==null||airport.runways.Length!=2||airport.threshold.Length!=2||routes.Length!=6||catalog.Length!=9)throw new ArgumentException("Source activity inventory mismatch");
            var ids=new HashSet<string>();int races=0,missions=0;foreach(var a in catalog){if(!ids.Add(a.id)||a.points.Length<2||a.reward<0)throw new ArgumentException("Invalid activity");if(a.kind=="race")races++;else if(a.kind=="mission")missions++;else throw new ArgumentException("Unknown activity");if(a.mode!="land"&&a.mode!="air"&&a.mode!="sea"&&a.mode!="dive")throw new ArgumentException("Unknown mode");foreach(var p in a.points)if(!(p.r>0))throw new ArgumentException("Invalid activity point");}
            if(races!=4||missions!=5||Math.Abs(shipSurface-.066)>1e-6)throw new ArgumentException("Invalid source inventory");
        }
    }
    public struct AirSeaPose {
        public double x,y,z,yaw,bank;public string phase;
        public AirSeaPose(double x,double y,double z,double yaw,double bank=0,string phase=""){this.x=x;this.y=y;this.z=z;this.yaw=yaw;this.bank=bank;this.phase=phase;}
    }
    public sealed class AircraftRoutes {
        sealed class Key {public double t,x,y,z;public string phase; public Key(double t,double x,double y,double z,string p){this.t=t;this.x=x;this.y=y;this.z=z;phase=p;}}
        readonly Key[][] runway=new Key[2][];
        public AircraftRoutes(Airport a){for(int i=0;i<2;i++){double x=a.x,z=a.runways[i],w=a.threshold[0];
            runway[i]=new[]{new Key(0,x-235,.4,z+31,"地上走行"),new Key(16,x-225,.4,z+31,"誘導路"),new Key(23,x-226,.4,z,"進入"),new Key(35,x+61,.5,z,"離陸滑走"),new Key(47,x+358,52+28*i,z,"上昇"),new Key(61,x+445,115+27*i,z-42,"巡航"),new Key(87,x-445,121+30*i,z-150,"巡航"),new Key(102,x-427,65+14*i,z+7,"降下"),new Key(113,w-20,7.3,z,"最終進入"),new Key(122,w+134,.6,z,"着陸"),new Key(132,x+225,.42,z,"着陸滑走"),new Key(139,x+224,.4,z+31,"退避"),new Key(155,x-235,.4,z+31,"地上走行")};
        }}
        public AirSeaPose Plane(int i,double time){
            if(i<2){double t=TrafficSimulation.Mod(time+34*i,155);var keys=runway[i];int j=1;while(j<keys.Length-1&&keys[j].t<=t)j++;var a=keys[j-1];var b=keys[j];double f=(t-a.t)/(b.t-a.t);return new AirSeaPose(a.x+(b.x-a.x)*f,a.y+(b.y-a.y)*f+.83,a.z+(b.z-a.z)*f,Math.Atan2(b.x-a.x,b.z-a.z),0,a.phase);}
            int d=i%5;double v=time*(.046+.005*d)+2.399963*i,rx=155+17*d,rz=235-13*d;
            return new AirSeaPose(186*(d-2)+Math.Cos(v)*rx,63+i%6*15+7*Math.Sin(2*v+i),Math.Sin(v)*rz-30,Math.Atan2(-Math.Sin(v)*rx,Math.Cos(v)*rz),.18+i%3*.08);
        }
        public static AirSeaPose Ship(ShipRoute r,double t,double surface){
            double a=.078*t+1.413*r.id;return new AirSeaPose(r.x+r.len*Math.Sin(a),surface+.28,r.z+2.4*Math.Cos(a),Math.Cos(a)>=0?Math.PI/2:-Math.PI/2);
        }
    }
    [Serializable] public sealed class ActivityResult {public string id;public double best;public int completed,reward;}
    [Serializable] public sealed class ActivitySave {public int version=1;public ActivityResult[] results;}
    public sealed class ActivityRun {
        public ActivityRoute Route{get;private set;} public int Index{get;private set;} public double Elapsed{get;private set;}public bool Started{get;private set;}
        public ActivityPoint Target=>Route==null?null:Route.points[Index];
        public readonly Dictionary<string,ActivityResult> Results=new Dictionary<string,ActivityResult>();public ActivityResult Last{get;private set;}
        public double LastElapsed{get;private set;}
        public void Start(ActivityRoute a){Route=a;Index=0;Elapsed=0;Started=false;Last=null;}
        public void Stop(){Route=null;Started=false;Index=0;Elapsed=0;Last=null;}
        // Original source starts the timer only at checkpoint one, and requires mode plus horizontal and optional vertical proximity.
        public bool Tick(double dt,string mode,double x,double y,double z,bool eligible=true){
            if(Route==null)return false;if(Started)Elapsed+=dt;
            var p=Target;double dx=x-p.x,dz=z-p.z;
            if(!eligible||mode!=Route.mode||dx*dx+dz*dz>=p.r*p.r||(p.hasAltitude&&Math.Abs(y-p.y)>Math.Min(14,p.r)))return false;
            if(!Started){Started=true;Elapsed=0;}Index++;if(Index<Route.points.Length)return false;
            if(!Results.TryGetValue(Route.id,out var r)){r=new ActivityResult{id=Route.id};Results.Add(r.id,r);}
            r.best=r.completed==0?Elapsed:Math.Min(r.best,Elapsed);r.completed++;r.reward+=Route.reward;Last=r;LastElapsed=Elapsed;Route=null;return true;
        }
        public void Restore(ActivitySave save,ActivityRoute[] catalog){
            if(save==null||save.version!=1||save.results==null)return;
            foreach(var r in save.results){if(r==null||string.IsNullOrEmpty(r.id)||r.completed<=0||r.reward<0||r.best<0||double.IsNaN(r.best)||double.IsInfinity(r.best))continue;foreach(var a in catalog)if(a.id==r.id){Results[r.id]=r;break;}}
        }
        public ActivitySave Save(){var list=new List<ActivityResult>(Results.Values);list.Sort((a,b)=>string.CompareOrdinal(a.id,b.id));return new ActivitySave{results=list.ToArray()};}
    }
    // Original optional WORLD62 law-enforcement: nearest existing traffic car, increased route-following speed, and timed decay. Not fictitious pursuit logic.
    public sealed class PoliceRules {
        public bool Enabled{get;private set;}public int Level{get;private set;}public int TargetId{get;private set;}=-1;
        double quiet,clock;string signature;
        public void Enable(bool value){Enabled=value;if(!Enabled){Level=0;TargetId=-1;}}
        public void Raise(int level){if(Enabled){Level=Math.Min(3,Math.Max(level,Level));quiet=0;}}
        public static Approach ApproachAt(TrafficData data,Pose p){Approach best=null;double distance=55,s=Math.Sin(p.yaw),c=Math.Cos(p.yaw);foreach(var a in data.approaches){double dx=a.x-p.x,dz=a.z-p.z,d=dx*a.dx+dz*a.dz;if(d>=-1&&d<distance&&s*a.dx+c*a.dz>=.78&&Math.Abs(dx*a.dz-dz*a.dx)<.52*a.width){best=a;distance=d;}}return best;}
        public void Tick(double dt,bool land,Pose p,double speed,TrafficSimulation sim){
            if(!Enabled){sim.PoliceTargetId=-1;return;}quiet+=dt;clock+=dt;if(clock<.18)return;clock=0;
            if(land){var a=ApproachAt(sim.data,p);if(a!=null){string key=sim.data.signals[a.signal].name+a.axis+a.sign;double distance=(a.x-p.x)*a.dx+(a.z-p.z)*a.dz;if(distance>-1&&distance<1.6&&speed>3&&sim.SignalPhase(a)==Phase.Red&&signature!=key){signature=key;Raise(Math.Max(2,Level+1));}}else signature=null;if(a!=null&&speed>21&&Level==0)Raise(1);}
            if(Level>0){Agent target=null;foreach(var c in sim.cars)if(c.id==TargetId){target=c;break;}if(target==null||TrafficSimulation.Distance(target.pose,p)>160){TargetId=-1;double best=140;foreach(var c in sim.cars){double d=TrafficSimulation.Distance(c.pose,p);if(d>12&&d<best){best=d;TargetId=c.id;}}}}
            if(quiet>24&&Level>0){Level--;quiet=0;if(Level==0)TargetId=-1;}
            sim.PoliceTargetId=Level>0?TargetId:-1;
        }
    }
}
