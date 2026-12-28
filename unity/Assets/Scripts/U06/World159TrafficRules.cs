using System;
using System.Collections.Generic;
namespace World159.U06 {
    [Serializable] public sealed class TrafficData {
        public Signal[] signals; public Approach[] approaches; public Route[] routes; public Spawn[] cars; public int activeCount;
        public MapData map; public string sourceSha; public int sourceStops; public int addedWestStops;
    }
    [Serializable] public sealed class Signal { public int id; public string name; public double x,z,period,offset; }
    [Serializable] public sealed class Approach { public int id,signal,sign; public string axis,root; public double dx,dz,x,z,width,setback; public string[] lamps; }
    [Serializable] public sealed class Route { public int id; public double length; public Point[] points; public Stop[] stops; }
    [Serializable] public sealed class Point { public double x,z,s; }
    [Serializable] public sealed class Stop { public double s,clear; public string key; public int approach; }
    [Serializable] public sealed class Spawn { public int id,route; public double spawn; }
    [Serializable] public sealed class MapData { public Road[] roads; public Plot[] plots; public Marker[] markers; public Point[] shore; }
    [Serializable] public sealed class Road { public string name,kind; public double width; public Point[] points; }
    [Serializable] public sealed class Plot { public double x,z,w,d; public string kind; }
    [Serializable] public sealed class Marker { public string id,name,label,color; public double x,z; }
    public struct Pose {
        public double x,z,yaw; public Pose(double x,double z,double yaw=0){this.x=x;this.z=z;this.yaw=yaw;}
    }
    public enum Phase { Red,Yellow,Green }
    public sealed class Agent {
        public int id,route; public double s,v; public Pose pose,previous; public Stop committed,yellowStop;
    }
    public sealed class TrafficSimulation {
        public readonly TrafficData data;
        public readonly Agent[] cars;
        public double Time {get;private set;}
        public int PoliceTargetId=-1;
        readonly List<Snapshot>[] groups;
        readonly List<Agent> active=new List<Agent>(150);
        readonly Dictionary<long,List<Spatial>> grid=new Dictionary<long,List<Spatial>>();
        readonly Stack<List<Spatial>> reusable=new Stack<List<Spatial>>();
        readonly Dictionary<string,Agent> occupied=new Dictionary<string,Agent>();
        struct Snapshot { public Agent car; public double s; public Snapshot(Agent c){car=c;s=c.s;} }
        struct Spatial { public Agent car;public Pose p;public Spatial(Agent c,Pose p){car=c;this.p=p;} }
        public TrafficSimulation(TrafficData data,int count,Pose? player=null){
            this.data=data; Validate(data);count=Math.Min(Math.Max(count,0),data.cars.Length);cars=new Agent[count];
            groups=new List<Snapshot>[data.routes.Length];for(int i=0;i<groups.Length;i++)groups[i]=new List<Snapshot>();
            for(int i=0;i<count;i++){var spawn=data.cars[i];var r=data.routes[spawn.route];double s=Mod(spawn.spawn,r.length);
                // Native repair: avoid overlap and the corrected western stop zones at initialization.
                Pose p=Sample(r,s);for(int n=0;n<140;n++){bool bad=Occupancy(r,s)!=null||(player.HasValue&&Distance(p,player.Value)<8);for(int j=0;j<i&&!bad;j++)bad=Overlap(p,cars[j].pose)||(cars[j].route==spawn.route&&Math.Min(Mod(cars[j].s-s,r.length),Mod(s-cars[j].s,r.length))<6);if(!bad)break;s=Mod(s+3.17,r.length);p=Sample(r,s);}
                cars[i]=new Agent{id=spawn.id,route=spawn.route,s=s,pose=p,previous=p};}
        }
        public static void Validate(TrafficData d){
            if(d==null||d.signals==null||d.approaches==null||d.routes==null||d.cars==null)throw new ArgumentException("Traffic data incomplete");
            for(int i=0;i<d.signals.Length;i++)if(d.signals[i].id!=i||!(d.signals[i].period>8))throw new ArgumentException("Invalid signal");
            for(int i=0;i<d.approaches.Length;i++){var a=d.approaches[i];if(a.id!=i||a.signal<0||a.signal>=d.signals.Length||(a.axis!="x"&&a.axis!="z"))throw new ArgumentException("Invalid approach");}
            for(int i=0;i<d.routes.Length;i++){var r=d.routes[i];if(r.id!=i||r.points==null||r.points.Length<2||!(r.length>0)||r.stops==null)throw new ArgumentException("Invalid route");for(int p=1;p<r.points.Length;p++)if(!(r.points[p].s>r.points[p-1].s))throw new ArgumentException("Nonincreasing route distance");if(Math.Abs(r.points[r.points.Length-1].s-r.length)>.0001)throw new ArgumentException("Route distance mismatch");foreach(var stop in r.stops)if(stop.approach<0||stop.approach>=d.approaches.Length||string.IsNullOrEmpty(stop.key)||stop.s<0||stop.s>=r.length||stop.clear<=0)throw new ArgumentException("Invalid stop");}
            foreach(var c in d.cars)if(c.route<0||c.route>=d.routes.Length)throw new ArgumentException("Invalid spawn");
        }
        public static double Mod(double x,double n)=>(x%n+n)%n;
        static double Clamp(double x,double a,double b)=>Math.Min(b,Math.Max(a,x));
        public static double Distance(Pose a,Pose b)=>Math.Sqrt((a.x-b.x)*(a.x-b.x)+(a.z-b.z)*(a.z-b.z));
        public static Phase SignalPhase(Signal signal,string axis,double time){
            double half=signal.period/2,p=Mod(time+signal.offset,signal.period);string current=p<half?"x":"z";double local=p%half;
            return axis!=current||local>=half-1?Phase.Red:local<half-4?Phase.Green:Phase.Yellow;
        }
        public Phase SignalPhase(Approach approach)=>SignalPhase(data.signals[approach.signal],approach.axis,Time);
        public static Pose Sample(Route r,double s){
            s=Mod(s,r.length);int lo=1,hi=r.points.Length-1;while(lo<hi){int m=(lo+hi)>>1;if(r.points[m].s<=s)lo=m+1;else hi=m;}
            var a=r.points[lo-1];var b=r.points[lo];double f=(s-a.s)/(b.s-a.s);return new Pose(a.x+(b.x-a.x)*f,a.z+(b.z-a.z)*f,Math.Atan2(b.x-a.x,b.z-a.z));
        }
        public static bool Overlap(Pose a,Pose b){
            double x=b.x-a.x,z=b.z-a.z;if(x*x+z*z>21.5)return false;
            double g=Math.Sin(a.yaw),w=Math.Cos(a.yaw),q=Math.Sin(b.yaw),t=Math.Cos(b.yaw);
            bool Axis(double u,double v)=>Math.Abs(u*x+v*z)<2.06*(Math.Abs(u*g+v*w)+Math.Abs(u*q+v*t))+.88*(Math.Abs(u*w-v*g)+Math.Abs(u*t-v*q));
            return Axis(g,w)&&Axis(w,-g)&&Axis(q,t)&&Axis(t,-q);
        }
        public static Stop Occupancy(Route r,double s){foreach(var stop in r.stops){double d=Mod(s-stop.s,r.length);if(d>.002&&d<stop.clear)return stop;}return null;}
        static int Cell(double value)=>(int)Math.Floor(value/5);
        static long Key(int x,int z)=>((long)x<<32)|(uint)z;
        void Insert(Agent c,Pose p){long key=Key(Cell(p.x),Cell(p.z));if(!grid.TryGetValue(key,out var list)){list=reusable.Count>0?reusable.Pop():new List<Spatial>(4);grid.Add(key,list);}list.Add(new Spatial(c,p));}
        public void AdvanceClock(double dt){Time+=Math.Max(0,dt);}
        // Original source simulation (so): snapshot per-route gaps, shared intersection occupancy,
        // yellow commitment, player avoidance, spatially hashed oriented rectangle collision.
        public void Step(double dt,Pose center,double radius,Pose? player=null){
            if(dt<=0||dt>.5)throw new ArgumentOutOfRangeException(nameof(dt));
            active.Clear();occupied.Clear();foreach(var l in groups)l.Clear();foreach(var l in grid.Values){l.Clear();reusable.Push(l);}grid.Clear();
            foreach(var c in cars){c.previous=c.pose;double dx=c.pose.x-center.x,dz=c.pose.z-center.z;if(dx*dx+dz*dz>=radius*radius)continue;active.Add(c);groups[c.route].Add(new Snapshot(c));Insert(c,c.pose);var stop=Occupancy(data.routes[c.route],c.s);if(stop!=null)occupied[stop.key]=c;}
            foreach(var c in active){var r=data.routes[c.route];var others=groups[c.route];double gap=double.PositiveInfinity,old=c.s,candidateDistance=double.PositiveInfinity;Stop candidate=null;
                foreach(var a in others)if(a.car!=c)gap=Math.Min(gap,Math.Max(0,Mod(a.s-c.s,r.length)-6));
                foreach(var stop in r.stops){
                    double distance=Mod(stop.s-c.s,r.length);if(distance>35)continue;
                    var color=SignalPhase(data.approaches[stop.approach]);bool conflict=occupied.TryGetValue(stop.key,out var occupant)&&occupant!=c;
                    foreach(var a in others)if(a.car!=c&&Mod(a.s-stop.s,r.length)<stop.clear+6){conflict=true;break;}
                    if(conflict){gap=Math.Min(gap,distance);continue;}
                    bool commit=color==Phase.Yellow&&c.yellowStop!=stop&&distance<c.v*c.v/8.8+c.v*dt;
                    if(color==Phase.Green||commit||c.committed==stop){if(color==Phase.Green){c.committed=null;if(c.yellowStop==stop)c.yellowStop=null;}if(commit)c.committed=stop;if(distance<candidateDistance){candidate=stop;candidateDistance=distance;}}
                    else {if(color==Phase.Yellow)c.yellowStop=stop;gap=Math.Min(gap,distance);}
                }
                if(player.HasValue){var p=player.Value;double x=p.x-c.pose.x,z=p.z-c.pose.z,s=Math.Sin(c.pose.yaw),t=Math.Cos(c.pose.yaw),front=x*s+z*t,side=x*t-z*s;if(front>0&&Math.Abs(side)<2.6)gap=Math.Min(gap,Math.Max(0,front-5.2));}
                c.v=Clamp(Math.Min(c.id==PoliceTargetId?12:9,Math.Sqrt(8.8*gap)),Math.Max(0,c.v-4.4*dt),c.v+2.1*dt);double move=Math.Min(gap,c.v*dt);Pose next=Sample(r,old+move);
                bool blocked=false;int bx=Cell(next.x),bz=Cell(next.z);
                for(int j=-1;j<=1&&!blocked;j++)for(int k=-1;k<=1&&!blocked;k++)if(grid.TryGetValue(Key(bx+k,bz+j),out var bucket))foreach(var a in bucket)if(a.car!=c&&Overlap(next,a.p)&&(!Overlap(c.pose,a.p)||Distance(next,a.p)<Distance(c.pose,a.p))){blocked=true;break;}
                if(blocked||(player.HasValue&&Distance(next,player.Value)<4.2&&Distance(next,player.Value)<Distance(c.pose,player.Value))){move=0;next=c.pose;}
                if(move<c.v*dt-1e-4)c.v=move/dt;if(candidate!=null&&move>candidateDistance+.001)occupied[candidate.key]=c;
                c.s=Mod(old+move,r.length);if(c.committed!=null&&Mod(c.committed.s-c.s,r.length)>40)c.committed=null;c.pose=next;Insert(c,next);
            }
        }
        public bool Blocks(Pose before,Pose after){foreach(var c in cars)if(Overlap(after,c.pose)&&(!Overlap(before,c.pose)||Distance(after,c.pose)<Distance(before,c.pose)))return true;return false;}
    }
}
