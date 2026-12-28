using System;
using System.Collections.Generic;
using System.IO;
using System.IO.Compression;
using World159.U07;
namespace World159.U09 {
    [Serializable] public sealed class MarineReference {public double x,y,z,shore;}
    [Serializable] public sealed class MarineReferences {public MarineReference wreck,relay,port;}
    [Serializable] public sealed class MarineDecor {public double x,y,z,height;public string type,area;}
    [Serializable] public sealed class MarineConfig {
        public string schema,sourceSha,htmlSha;public string[] waterParts,species;public int[] counts;public MarineReferences refs;public MarineDecor[] decor;public int defaultFish;
        public void Validate(){if(schema!="W159_MARINE_1"||sourceSha!="e1fb33e76d75ce7ba2bf41104de4fa77877edb84bfa6a2435ef16e1356d912a4"||htmlSha!="0486d478bb8c1bb72651fd2d7c1e74ac0be26cdf7cf2dadb8900c663ec60e86d"||species.Length!=6||decor.Length!=120||counts.Length!=4||waterParts.Length<1||refs==null)throw new InvalidDataException("U09 original marine inventory");}
    }
    public struct MarineWater {
        public int kind;public double surface,depth;public double Bottom=>surface-depth;
        public MarineWater(int kind,double depth){this.kind=kind;this.depth=depth;surface=kind==3?.066:.075;}
        public WaterSample Legacy=>new WaterSample(surface,Bottom);
    }
    public sealed class MarineGrid {
        public readonly int Cols,Rows,Step;public readonly double X0,Z0;
        public readonly int[] Counts=new int[4];readonly byte[] cells;
        public MarineGrid(byte[][] parts){
            using(var buf=new MemoryStream()){foreach(var part in parts)buf.Write(part,0,part.Length);buf.Position=0;
                using(var gz=new GZipStream(buf,CompressionMode.Decompress))using(var reader=new BinaryReader(gz)){
                    if(reader.ReadUInt32()!=0x5739334d)throw new InvalidDataException("U09 water signature");
                    Cols=reader.ReadInt32();Rows=reader.ReadInt32();Step=reader.ReadInt32();X0=reader.ReadDouble();Z0=reader.ReadDouble();
                    if(Cols!=932||Rows!=1261||Step!=2||X0!=-960||Z0!=-920)throw new InvalidDataException("U09 water extent mismatch");
                    cells=reader.ReadBytes(Cols*Rows*3);if(cells.Length!=Cols*Rows*3||gz.ReadByte()!=-1)throw new InvalidDataException("U09 grid length");
                }}
            for(int n=0;n<cells.Length;n+=3){int k=cells[n];if(k>3)throw new InvalidDataException("Unknown source water kind");Counts[k]++;}
        }
        int Kind(int n)=>cells[n*3];double Depth(int n)=>(cells[n*3+1]|(cells[n*3+2]<<8))/1000.0;
        public bool Node(int i,int j,out MarineWater w){w=default;if(i<0||j<0||i>=Cols||j>=Rows)return false;int n=j*Cols+i,k=Kind(n);if(k==0)return false;w=new MarineWater(k,Depth(n));return true;}
        // Only the sampled source domain; require matching wet adjacent nodes for interpolation. Dry shores are not extrapolated.
        public bool Sample(double x,double z,out MarineWater w){
            w=default;double fx=(x-X0)/Step,fz=(z-Z0)/Step;if(double.IsNaN(fx)||double.IsNaN(fz)||fx<0||fz<0||fx>=Cols||fz>=Rows)return false;
            int i=(int)Math.Floor(fx),j=(int)Math.Floor(fz);double u=fx-i,v=fz-j;int a=j*Cols+i,k=Kind(a);if(k==0)return false;double h;
            if(u==0&&v==0)h=Depth(a);
            else{if(i>=Cols-1||j>=Rows-1)return false;int b=a+1,c=a+Cols,d=c+1;if(Kind(b)!=k||Kind(c)!=k||Kind(d)!=k)return false;h=(Depth(a)*(1-u)+Depth(b)*u)*(1-v)+(Depth(c)*(1-u)+Depth(d)*u)*v;}
            w=new MarineWater(k,h);return true;
        }
        public bool Hull(double x,double z,double yaw,out WaterSample w){
            w=default;if(!Sample(x,z,out var center))return false;w=center.Legacy;double s=Math.Sin(yaw),c=Math.Cos(yaw);
            for(int i=-1;i<=1;i+=2)for(int j=-1;j<=1;j+=2){double a=i*1.92,b=j>0?1.65:-1.55;if(!Sample(x+c*a+s*b,z-s*a+c*b,out var p))return false;w.bottom=Math.Max(w.bottom,p.Bottom);}
            return w.Depth>0;
        }
    }
    public struct FishSeed {
        public double x,z,phase,@base;public int group,type;
        public FishSeed(double x,double z,int group,double phase,int type,double b){this.x=x;this.z=z;this.group=group;this.phase=phase;this.type=type;@base=b;}
    }
    public struct FishPlayer {public double x,y,z;public FishPlayer(double x,double y,double z){this.x=x;this.y=y;this.z=z;}}
    public struct FishPose {public double x,y,z,yaw,bottom,avoidance;public int type;}
    public struct FishItem {public FishSeed seed;public FishPose p;public double fade;}
    public sealed class FishModel {
        public static readonly double[] Scale={.88,1.44,1.02,1.41,1.05,1.2},Speed={.57,.8,.43,.33,.44,.30};
        readonly MarineGrid water;readonly MarineConfig cfg;
        public FishModel(MarineGrid grid,MarineConfig config){water=grid;cfg=config;}
        public static int Type(FishSeed seed,MarineWater w)=>w.kind!=3?4:w.depth>24&&seed.type==2?5:w.depth<10?(seed.type==1?2:0):seed.type==2?1:seed.type==1?3:0;
        public bool Pose(FishSeed seed,double t,FishPlayer player,out FishPose result){
            result=default;if(!water.Sample(seed.x,seed.z,out var home)||home.depth<3)return false;int type=Type(seed,home);double speed=Speed[type],school=t*.19+seed.group,individual=t*speed+seed.phase;
            double a=seed.x+6.8*Math.Cos(school)+2*Math.Cos(individual),b=seed.z+6.8*Math.Sin(school)+1.6*Math.Sin(individual),dx=a-player.x,dz=b-player.z,d=Math.Sqrt(dx*dx+dz*dz);
            double avoid=Math.Pow(1-Math.Min(1,d/12),2)*4.8,x=a+dx/Math.Max(.75,d)*avoid,z=b+dz/Math.Max(.75,d)*avoid;
            if(!water.Sample(x,z,out var w)||w.depth<3)return false;
            var wreck=cfg.refs.wreck;var relay=cfg.refs.relay;
            if(wreck!=null&&Math.Abs(x-wreck.x)<16&&Math.Abs(z-wreck.z)<24)return false;
            if(relay!=null&&Math.Abs(x-relay.x)<13&&Math.Abs(z-relay.z)<20)return false;
            double depth=type==5?w.depth*.78:type==3?w.depth*.63:w.depth*(.15+seed.@base*.55);
            double y=Math.Max(w.Bottom+1.5,Math.Min(w.surface-.88,w.surface-depth+.28*Math.Sin(individual)));
            foreach(var o in cfg.decor){if(o.type=="sand")continue;double r=(o.type=="reef"?1.21:.58)+1;if(y<o.y+o.height+.6&&Math.Abs(x-o.x)<r&&Math.Abs(z-o.z)<r)return false;}
            result=new FishPose{x=x,y=y,z=z,yaw=Math.Atan2(-1.292*Math.Sin(school)-2*speed*Math.Sin(individual),1.292*Math.Cos(school)+1.6*speed*Math.Cos(individual)),type=type,bottom=w.Bottom,avoidance=avoid};return true;
        }
    }
    // Exact WORLD106 cell, seed generation, stable nearest-first selection and 70m radius.
    public sealed class FishSampler {
        const int CellSize=32,Reach=3;const double Radius=70,Margin=81;
        sealed class School {public double x,z;public FishSeed[] seeds;}
        sealed class Cell {public School[] schools;}
        struct Candidate {public FishSeed seed;public double distance;public int order;}
        readonly MarineGrid water;readonly FishModel model;
        readonly Dictionary<long,Cell> cells=new Dictionary<long,Cell>(),next=new Dictionary<long,Cell>();
        readonly List<Cell> ordered=new List<Cell>(49);readonly List<Candidate> candidates=new List<Candidate>(1200);readonly List<FishItem> result=new List<FishItem>(54);
        int cx=int.MinValue,cz=int.MinValue;public bool Active{get;private set;}public int Checks{get;private set;}public int Cells=>cells.Count;
        public int Seeds{get{int n=0;foreach(var c in ordered)foreach(var s in c.schools)n+=s.seeds.Length;return n;}}
        public FishSampler(MarineGrid water,FishModel model){this.water=water;this.model=model;}
        public static double Random(int seed){unchecked{uint s=(uint)seed;s=(s^(s>>16))*0x21f0aaadU;s=(s^(s>>15))*0x735a2d97U;return (s^(s>>15))/4294967296.0;}}
        static long Key(int x,int z)=>((long)x<<32)|(uint)z;
        static double Sq(double x)=>x*x;
        Cell Make(int x,int z){unchecked{int salt=x*1597334677^(int)((uint)z*3812015801U);var schools=new List<School>(3);
            for(int school=0;school<3;school++){int id=salt+school*433;double sx=(x+.16+.68*Random(id+11))*CellSize,sz=(z+.16+.68*Random(id+13))*CellSize;Checks++;
                if(!water.Sample(sx,sz,out var w)||w.depth<3)continue;var seeds=new FishSeed[8];for(int i=0;i<8;i++){int seed=id+i*117,type=i==0&&w.depth>8?2:i%3==0?1:0;seeds[i]=new FishSeed(sx+(Random(seed+21)-.5)*6,sz+(Random(seed+37)-.5)*6,(int)((uint)salt%997)+school,Random(seed+59)*6.283,type,type==2?.68:.18+.27*Random(seed+91));}
                schools.Add(new School{x=sx,z=sz,seeds=seeds});
            }return new Cell{schools=schools.ToArray()};}}
        public List<FishItem> Sample(FishPlayer player,bool enabled,int budget,double t){
            Active=enabled&&budget>0;Checks=0;result.Clear();if(!Active){cells.Clear();next.Clear();ordered.Clear();cx=cz=int.MinValue;return result;}
            int x=(int)Math.Floor(player.x/CellSize),z=(int)Math.Floor(player.z/CellSize);if(x!=cx||z!=cz){next.Clear();ordered.Clear();
                for(int dz=-Reach;dz<=Reach;dz++)for(int dx=-Reach;dx<=Reach;dx++){int xx=x+dx,zz=z+dz;double nx=Math.Max(xx*CellSize,Math.Min(player.x,(xx+1)*CellSize)),nz=Math.Max(zz*CellSize,Math.Min(player.z,(zz+1)*CellSize));if(Sq(nx-player.x)+Sq(nz-player.z)>Sq(Radius+CellSize*1.42))continue;long key=Key(xx,zz);if(!cells.TryGetValue(key,out var cell))cell=Make(xx,zz);next.Add(key,cell);ordered.Add(cell);}
                cells.Clear();foreach(var p in next)cells.Add(p.Key,p.Value);cx=x;cz=z;
            }
            candidates.Clear();double sr=Margin+Math.Sqrt(18);int order=0;
            foreach(var c in ordered)foreach(var school in c.schools){if(Sq(school.x-player.x)+Sq(school.z-player.z)>=Sq(sr))continue;
                foreach(var seed in school.seeds){double h=Sq(seed.x-player.x)+Sq(seed.z-player.z);if(h<Margin*Margin)candidates.Add(new Candidate{seed=seed,distance=h,order=order++});}}
            candidates.Sort((a,b)=>{int d=a.distance.CompareTo(b.distance);return d!=0?d:a.order.CompareTo(b.order);});
            foreach(var cand in candidates){if(result.Count>=budget)break;if(!model.Pose(cand.seed,t,player,out var p))continue;double d=Sq(p.x-player.x)+Sq(p.y-player.y)+Sq(p.z-player.z);if(d>=Radius*Radius)continue;result.Add(new FishItem{seed=cand.seed,p=p,fade=Math.Min(1,(Radius-Math.Sqrt(d))/9)});}
            return result;
        }
    }
    public static class MarineVisualRules {
        static double Clamp(double x,double a,double b)=>Math.Min(b,Math.Max(a,x));
        public static double Smooth(double x,double a,double b){double t=Clamp((x-a)/(b-a),0,1);return t*t*(3-2*t);}
        public static void Atmosphere(double depth,out double r,out double g,out double b,out double density,out double tint){
            double p=Smooth(depth,0,50);r=.044-.03*p;g=.253-.192*p;b=.307-.199*p;density=.02+.034*p;tint=.22*(1-Math.Min(1,depth/8));
        }
        public static double BedTone(double x,double z)=>.5+.5*Math.Sin(.29*x+.18*z)*Math.Cos(.25*z);
        public static void BedColor(int kind,double x,double z,out double r,out double g,out double b){double t=BedTone(x,z);if(kind==3){r=.34+.17*t;g=.32+.15*t;b=.23+.11*t;}else if(kind==2){r=.21+.1*t;g=.24+.11*t;b=.17+.09*t;}else{r=.25+.09*t;g=.21+.09*t;b=.15+.07*t;}}
        public static void Particle(int i,double time,FishPlayer camera,MarineGrid grid,out double x,out double y,out double z){x=camera.x+10*Math.Sin(75.1*i);z=camera.z+10*Math.Cos(51.17*i);double bob=2.9*Math.Sin(26.93*i+time*(i%9==0?.9:.12));y=grid.Sample(x,z,out var w)&&w.depth>.35?Clamp(camera.y+bob,w.Bottom+.2,w.surface-.15):camera.y-200;}
    }
}
