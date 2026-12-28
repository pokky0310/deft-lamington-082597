using System;
using System.IO;
using System.IO.Compression;
namespace World159.U07 {
    public enum NexusMode { Land,Air,Sea,Dive }
    public struct Vec { public double x,y,z;public Vec(double x,double y,double z){this.x=x;this.y=y;this.z=z;} }
    public struct Quat {
        public double x,y,z,w;public Quat(double x,double y,double z,double w){this.x=x;this.y=y;this.z=z;this.w=w;}
        public static Quat Mul(Quat a,Quat b)=>new Quat(a.w*b.x+a.x*b.w+a.y*b.z-a.z*b.y,a.w*b.y-a.x*b.z+a.y*b.w+a.z*b.x,a.w*b.z+a.x*b.y-a.y*b.x+a.z*b.w,a.w*b.w-a.x*b.x-a.y*b.y-a.z*b.z);
        public static Quat Euler(double x,double y,double z,bool zxy=false){var a=new Quat(Math.Sin(x/2),0,0,Math.Cos(x/2));var b=new Quat(0,Math.Sin(y/2),0,Math.Cos(y/2));var c=new Quat(0,0,Math.Sin(z/2),Math.Cos(z/2));return zxy?Mul(Mul(c,a),b):Mul(Mul(a,b),c);}
    }
    public struct RigPose {
        public Vec p,s;public Quat q;public bool visible;
        public RigPose(Vec p,Quat q,Vec s,bool v){this.p=p;this.q=q;this.s=s;visible=v;}
        public static RigPose From(double[] v,bool visible)=>new RigPose(new Vec(v[0],v[1],v[2]),new Quat(v[3],v[4],v[5],v[6]),new Vec(v[7],v[8],v[9]),visible);
    }
    [Serializable] public sealed class RigNode { public string role,uuid,path; public double[] rest,capturePosition; public bool visible; }
    [Serializable] public sealed class RigData { public string schema,sourceRoot;public double duration,radius;public int nodeCount;public RigNode[] nodes; }
    // Exact NEXUS01.js state and draw() coefficients from the Stage207 source.
    public sealed class NexusMorph {
        public const double Duration=2.8,Radius=2.43,EffectiveRadius=Radius*1.298,SpinSpeed=.1404*7*1.1,DiveRate=.1404*7/.6;
        public NexusMode Mode{get;private set;}=NexusMode.Land;
        public double Progress{get;private set;}=1; public double Spin{get;private set;} public double Orbit{get;private set;} public double GarageFold{get;private set;}
        readonly double[] before={1,0,0,0},weights={1,0,0,0};
        public double Weight(int i)=>weights[i];
        public static double Clamp(double x,double a,double b)=>Math.Min(b,Math.Max(a,x));
        public static double Smooth(double x){x=Clamp(x,0,1);return x*x*(3-2*x);}
        public void Update(NexusMode target,double dt,bool park=false){
            if(dt<0||double.IsNaN(dt)||double.IsInfinity(dt))throw new ArgumentOutOfRangeException(nameof(dt));
            GarageFold=park?1:Math.Max(0,GarageFold-dt*2);
            if(target!=Mode){Array.Copy(weights,before,4);Mode=target;Progress=0;if(Mode==NexusMode.Dive)Orbit=0;}
            Progress=Math.Min(1,Progress+dt/Duration+2.220446049250313e-16);
            bool viaSea=Mode==NexusMode.Air&&before[1]<.999,reach=viaSea&&Progress<=.5;
            double k=Smooth(viaSea?(reach?Progress*2:Progress*2-1):Progress);
            for(int i=0;i<4;i++){double start=viaSea&&!reach?(i==2?1:0):before[i],end=reach?(i==2?1:0):(i==(int)Mode?1:0);weights[i]=start*(1-k)+end*k;}
            Spin=(Spin+SpinSpeed*dt)%(2*Math.PI);
            if(Mode==NexusMode.Dive&&Progress>=.70)Orbit+=DiveRate*dt*Smooth((Progress-.70)/.18);
            if(weights[3]==0)Orbit=0;
        }
        public double RingWidth=>.43-.27*Smooth(weights[3]/.40);
        public double RingDepth=>.23-.115*Smooth(weights[3]/.08)-.07*Smooth(weights[3]/.40);
        public double AirPhysics=>Mode==NexusMode.Air?Smooth(Progress):Mode==NexusMode.Land?1-Smooth(Progress):0;
        public RigPose Pose(RigNode node){
            var p=RigPose.From(node.rest,node.visible);double land=weights[0],air=weights[1],sea=weights[2],dive=weights[3];
            double split=Smooth(dive/.40),xBlend=Smooth((dive-.40)/.34),free=Smooth((dive-.70)/.18);
            string role=node.role;double sign=role.EndsWith("L")||role.EndsWith("Left")?-1:1;
            switch(role){
                case "assembly":p.p.y=((EffectiveRadius-.69)*land+(EffectiveRadius-1.82)*air+.18*sea)*(1-GarageFold*land)+.30*GarageFold*land;break;
                case "nose":p.p.x=-.34*air-.17*dive+.10*sea;break;
                case "shoulderL":case "shoulderR":p.q=Quat.Euler(-sign*(air*.54+sea*.20+dive*.35),0,0);break;
                case "wingL":case "wingR":p.s.z=.19+.81*air+.15*sea+.06*dive;p.q=Quat.Euler(sign*.18*air,0,0);break;
                case "foilL":case "foilR":p.visible=sea>.001;p.s.y=.16+.84*sea;break;
                case "finL":case "finR":p.s.y=.28+.72*dive;p.q=Quat.Euler(sign*.24*dive,0,0);break;
                case "jetL":case "jetR":p.p.x=2.05+.43*air+.16*sea+.30*dive;break;
                case "hatchL":case "hatchR":p.p.z=sign*(.075+.24*(air+sea+dive));break;
                case "aero":p.q=Quat.Euler(.13*air+.05*sea,0,0);p.p.y=.12*air;break;
                case "noseLeft":case "noseRight":p.q=Quat.Euler(0,sign*(.48*sea-.20*air+.12*dive),.15*air-.24*dive+.04*sea);p.p.z=sign*(.31+.15*sea+.025*air+.07*dive);p.p.y=.31+.065*air-.12*dive;break;
                case "lance":p.p.x=-.47*air+.10*sea+.09*dive;p.p.y=.06*air;p.s=new Vec(1,.20+.80*air,.20+.80*air);break;
                case "intake":p.s.y=.12+.88*sea;p.p.z=0;break;
                case "keel":p.p.y=-.34*dive;p.s=new Vec(1,.08+.92*dive,.12+.88*dive);break;
                case "pivot0":case "pivot1":
                    int i=role=="pivot0"?0:1;sign=i==0?-1:1;double angle=Orbit*sign;
                    p.visible=i==0||split>.0001;p.p=new Vec(2.3*air+Math.Sin(angle)*.22*free,-.78*sea,sign*(.115*Smooth(dive/.08)+.18*split)+Math.Cos(angle)*.18*free);
                    p.s=new Vec(1.298,1.298,1.298);p.q=Quat.Euler(Math.Sin(angle*.73)*.58*free+Math.PI/2*(sea+land*GarageFold),sign*Math.PI/4*xBlend+angle*dive+Math.PI/2*air,Math.Sin(angle*.52)*.45*free,true);break;
                case "spin0":case "spin1":p.q=Quat.Euler(0,0,dive>0?0:Spin);break;
                case "rail0":case "rail1":p.s=new Vec(Radius-RingWidth+.045,Radius-RingWidth+.045,1);p.p.z=RingDepth+.021;break;
                case "band0":case "band1":break;
                default:if(role.StartsWith("spine",StringComparison.Ordinal)){int j=int.Parse(role.Substring(5));p.p.y=.40+(air*.13+sea*.06+dive*.20)*(1+.2*Math.Sin(j*1.2));}else throw new ArgumentException("Unknown rig role "+role);break;
            }return p;
        }
        public static Vec RingVertex(int index,double width,double depth){int corner=index%4,i=index/4;double a=i*2*Math.PI/104,r=corner<2?Radius:Radius-width;return new Vec(r*Math.Cos(a),r*Math.Sin(a),corner==0||corner==3?-depth:depth);}
    }
    public struct WaterSample { public double surface,bottom;public double Depth=>surface-bottom;public WaterSample(double s,double b){surface=s;bottom=b;} }
    public sealed class World159WaterGrid {
        readonly int cols,rows,step;readonly double x0,z0;readonly ushort[] surface,depth;
        public int WetSamples{get;}
        public World159WaterGrid(byte[] bytes){
            using(var mem=new MemoryStream(bytes))using(var gz=new GZipStream(mem,CompressionMode.Decompress))using(var r=new BinaryReader(gz)){
                if(r.ReadUInt32()!=0x57373057)throw new InvalidDataException("Original water grid signature");
                cols=r.ReadInt32();rows=r.ReadInt32();step=r.ReadInt32();x0=r.ReadDouble();z0=r.ReadDouble();
                if(cols!=234||rows!=316||step!=8||x0!=-960||z0!=-920)throw new InvalidDataException("Original water grid dimensions");
                surface=new ushort[cols*rows];depth=new ushort[surface.Length];int wet=0;for(int i=0;i<surface.Length;i++){surface[i]=r.ReadUInt16();depth[i]=r.ReadUInt16();if(surface[i]!=65535)wet++;}WetSamples=wet;
            }
        }
        public bool Sample(double x,double z,out WaterSample w){
            w=default;double fx=(x-x0)/step,fz=(z-z0)/step;int ix=(int)Math.Floor(fx),iz=(int)Math.Floor(fz);
            if(ix<0||iz<0||ix>=cols-1||iz>=rows-1)return false;int i=iz*cols+ix;int j=i+cols;
            if(surface[i]==65535||surface[i+1]==65535||surface[j]==65535||surface[j+1]==65535)return false;
            double s=Math.Min(Math.Min(surface[i],surface[i+1]),Math.Min(surface[j],surface[j+1]))/1000.0;
            // Conservative top-of-bottom instead of extrapolating into unsampled shore.
            double b=Math.Max(Math.Max((int)surface[i]-depth[i],(int)surface[i+1]-depth[i+1]),Math.Max((int)surface[j]-depth[j],(int)surface[j+1]-depth[j+1]))/1000.0;
            w=new WaterSample(s,b);return w.Depth>0;
        }
        public bool Hull(double x,double z,double yaw,out WaterSample w){
            if(!Sample(x,z,out w))return false;double sin=Math.Sin(yaw),cos=Math.Cos(yaw);
            for(int side=-1;side<=1;side+=2)for(int f=-1;f<=1;f+=2){double a=side*1.92,b=f>0?1.65:-1.55;if(!Sample(x+cos*a+sin*b,z-sin*a+cos*b,out var c))return false;w.bottom=Math.Max(w.bottom,c.bottom);}
            return w.Depth>0;
        }
    }
    public static class NexusMotion {
        public static double Speed(double v,double pedal,double flight,NexusMode mode,bool brake,double dt){
            pedal=NexusMorph.Clamp(pedal,-1,1);
            double target=pedal*(flight>.3?185:mode==NexusMode.Dive?(pedal<0?11:24):mode==NexusMode.Sea?(pedal<0?14:35):110)/3.6;
            double accel=flight>.3?20:mode==NexusMode.Sea||mode==NexusMode.Dive?4:14;
            v+=NexusMorph.Clamp(target-v,-accel*dt,accel*dt);if(brake)v*=Math.Max(0,1-5*dt);if((mode==NexusMode.Sea||mode==NexusMode.Dive)&&pedal==0)v*=Math.Exp(-.7*dt);return v;
        }
        public static double Turn(double v,double steer,double flight,NexusMode mode,double dt)=>-NexusMorph.Clamp(steer,-1,1)*(flight>.4?.75:1.28)*dt*(mode==NexusMode.Dive?.86:NexusMorph.Clamp(Math.Abs(v)/8,0,1))*(v<0?-1:1);
        public static double LiftVelocity(double vertical,double lift,double dt)=>vertical+(23*NexusMorph.Clamp(lift,-1,1)-1.25*vertical)*dt;
        public static double AirHeight(double y,double vertical,double flight,double dt,double floor,double ceiling)=>NexusMorph.Clamp(Math.Max(y+(vertical+.18*flight)*dt,floor+.69+1.13*flight),.05,ceiling);
        public static double FloatVelocity(double y,double vertical,double surface,double time,double dt)=>vertical+(31*(surface+.6+.042*Math.Sin(2.4*time)-y)-11.2*vertical)*dt;
        public static double FloatHeight(double y,double vertical,WaterSample w,double dt)=>Math.Max(w.bottom+.48,y+vertical*dt);
        public static double DiveVelocity(double vertical,double lift,double dt){double target=lift*(lift<0?2.8:3.45);return target+(vertical-target)*Math.Exp(-4.3*dt);}
        public static double DiveHeight(double y,double vertical,WaterSample w,double dt)=>NexusMorph.Clamp(y+vertical*dt,Math.Min(w.surface+.61,Math.Max(w.bottom+NexusMorph.EffectiveRadius+.16,w.surface-52)),w.surface+.61);
    }
}
