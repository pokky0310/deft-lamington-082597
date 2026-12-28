using System;
using System.Collections.Generic;
namespace World159.U10 {
    public static class ParkingRules {
        public const double Duration=20;
        public static readonly string[] Defaults={"nexus01","aconcept95","morphis01","manta","manta-classic",null};
        public static string[] Normalize(string[] ids,string[] requested){
            var result=new string[6];var set=new HashSet<string>();
            for(int i=0;i<6;i++){string id=requested!=null&&requested.Length>i?requested[i]:null;if(id!=null&&Array.IndexOf(ids,id)>=0&&set.Add(id))result[i]=id;}return result;
        }
        public static ParkingPlan Plan(string[] ids,string[] slots,string id){
            slots=Normalize(ids,slots);int i=Array.IndexOf(slots,id);
            if(id==null||Array.IndexOf(ids,id)<0)throw new ArgumentException("Unknown source parking ID");
            if(i>=0){int side=i<3?-1:1;return new ParkingPlan{id=id,favorite=true,favoriteIndex=i,deck=-1,slot=i,side=side,x=10.2*side,y=0,z=11+i%3*9,yaw=-2*side*Math.PI/3,number="B1-D"+(i+1)};}
            int n=0;foreach(string car in ids){if(Array.IndexOf(slots,car)>=0)continue;if(car==id){int deck=n/10,j=n%10,side=j%2==1?1:-1;return new ParkingPlan{id=id,favorite=false,favoriteIndex=-1,deck=deck,slot=j,side=side,x=9*side,y=-12-8*deck,z=9+9*(j/2),yaw=side==1?-Math.PI/2:Math.PI/2,number="B"+(deck+2)+"-"+(j+1).ToString("00")};}n++;}
            throw new ArgumentException("No source bay");
        }
        public static bool SameBay(string[] ids,string id,string[] before,string[] after){return Plan(ids,before,id).number==Plan(ids,after,id).number;}
        public static double Smooth(double x){x=Math.Min(1,Math.Max(0,x));return x*x*(3-2*x);}
        public static ParkingPose Pose(ParkingPlan p,double clock){
            double t=Math.Max(0,Math.Min(Duration,clock));
            if(p.favorite)return new ParkingPose{x=p.x*Smooth((t-10)/3),y=-4.6*Smooth((t-1)/4)*(1-Smooth((t-13)/4)),z=p.z*Smooth((t-5)/5),yaw=p.yaw*Smooth((t-17)/2),@lock=Smooth(t)*(1-Smooth(t-19)),sideShift=Smooth((t-10)/.35),phase=t<1?"lock":t<5?"lower":t<10?"rail":t<13?"side":t<17?"rise":t<19?"rotate":"display",cradleY=-4.6*Smooth((t-1)/4)};
            double g=6+2*p.deck,w=1+g,z=w+5,end=z+2,turn=end+1;
            double y=p.y*Smooth((t-1)/g);
            return new ParkingPose{x=p.x*Smooth((t-z-.35)/1.65),y=y,z=p.z*Smooth((t-w)/5),yaw=p.yaw*Smooth(t-end),@lock=Smooth(t)*(1-Smooth((t-turn)/(20-turn))),sideShift=Smooth((t-z)/.35),phase=t<1?"lock":t<w?"lower":t<z?"rail":t<end?"side":t<turn?"rotate":"display",cradleY=y};
        }
        public static double Cradle(ParkingPlan p,ParkingPose pose,double t){double w=p.favorite?10:12+2*p.deck;return pose.cradleY*(1-Smooth((t-w)/Math.Max(1,20-w)));}
        // Native Feet represent floor contact, unlike the original avatar origin at +1.01m.
        public static bool NearTerminal(double x,double floorHeight,double z,bool walking,bool passenger,bool house,double walkFloor){
            return walking&&!passenger&&!house&&walkFloor==0&&Math.Abs(floorHeight)<1.6&&Math.Sqrt((x-2.8)*(x-2.8)+(z-7.15)*(z-7.15))<=2.7;
        }
        public static bool SafeToPark(double x,double z)=>!(Math.Abs(x)<4.65&&Math.Abs(z)<4.65);
    }
    [Serializable] public struct ParkingPlan {public string id,number;public bool favorite;public int favoriteIndex,deck,slot,side;public double x,y,z,yaw;}
    public struct ParkingPose {public double x,y,z,yaw,@lock,sideShift,cradleY;public string phase;}
    public enum ParkingStatus {Ready,Parking,Parked,Retrieving}
    public sealed class ParkingRun {
        public ParkingStatus Status{get;private set;}=ParkingStatus.Ready;
        public double Clock{get;private set;}
        public ParkingPlan Current{get;private set;}
        public bool Busy=>Status==ParkingStatus.Parking||Status==ParkingStatus.Retrieving;
        public bool StartPark(ParkingPlan plan){if(Status!=ParkingStatus.Ready)return false;Current=plan;Clock=0;Status=ParkingStatus.Parking;return true;}
        public bool StartRetrieve(ParkingPlan plan){if(Status!=ParkingStatus.Parked)return false;Current=plan;Clock=20;Status=ParkingStatus.Retrieving;return true;}
        public void Tick(double dt){if(double.IsNaN(dt)||dt<0)throw new ArgumentException("dt");if(Status==ParkingStatus.Parking){Clock=Math.Min(20,Clock+dt);if(Clock>=20)Finish();}else if(Status==ParkingStatus.Retrieving){Clock=Math.Max(0,Clock-dt);if(Clock<=0)Finish();}}
        public void Finish(){if(Status==ParkingStatus.Parking){Clock=20;Status=ParkingStatus.Parked;}else if(Status==ParkingStatus.Retrieving){Clock=0;Status=ParkingStatus.Ready;}}
        public ParkingPose Pose=>ParkingRules.Pose(Current,Clock);
    }
}
