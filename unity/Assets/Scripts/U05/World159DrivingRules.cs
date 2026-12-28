using System;
namespace World159.U05 {
    // Source coordinates, right-handed Three.js. Conversion to Unity mirror-Z is at the adapter.
    public readonly struct SourcePoint {
        public readonly double X,Y,Z;
        public SourcePoint(double x,double y,double z){X=x;Y=y;Z=z;}
        public static SourcePoint operator +(SourcePoint a,SourcePoint b)=>new SourcePoint(a.X+b.X,a.Y+b.Y,a.Z+b.Z);
        public static SourcePoint operator -(SourcePoint a,SourcePoint b)=>new SourcePoint(a.X-b.X,a.Y-b.Y,a.Z-b.Z);
        public static SourcePoint operator *(SourcePoint a,double s)=>new SourcePoint(a.X*s,a.Y*s,a.Z*s);
        public double Length=>Math.Sqrt(X*X+Y*Y+Z*Z);
        public static SourcePoint Lerp(SourcePoint a,SourcePoint b,double t)=>a+(b-a)*t;
    }
    public static class DrivingRules {
        public const double RideDistance=3,ExitSpeed=.3,CarGroundOffset=.69,ShuttleSeconds=18,LiftSeconds=4.5,CaptureSeconds=.65;
        public const double LowerLevel=-5.976,UpperLevel=.13;
        public static double Clamp(double x,double lo,double hi)=>Math.Max(lo,Math.Min(hi,x));
        public static double Smooth(double x){x=Clamp(x,0,1);return x*x*(3-2*x);}
        // Exact Stage207 vj, gj, Qj.
        public static double Pedal(double x,double dead=.08)=>Math.Sign(x)*Clamp((Math.Abs(x)-dead)/(1-dead),0,1);
        public static double Speed(double current,double pedal,bool brake,double dt,bool basement=false){
            double wanted=brake?0:pedal*(basement?(pedal<0?2.1:3.3):(pedal<0?5:110.0/3.6));
            bool reversing=current*wanted<0;double target=reversing?0:wanted;
            bool decelerating=reversing||Math.Abs(target)<Math.Abs(current);
            double rate=brake?13:reversing?10:decelerating?(Math.Abs(pedal)<.001?(basement?6:5.5):8):(basement?5:8.5);
            double next=current+Clamp(target-current,-rate*dt,rate*dt);return Math.Abs(next)<.001?0:next;
        }
        public static double YawDelta(double speed,double steer,double dt,bool basement=false){
            double g=Math.Abs(speed);return g<.02?0:-steer*Math.Min(Math.Min(g*(basement?.5:.4),basement?2:1.85),(basement?3:6.2)/Math.Max(g,.1))*dt*Math.Sign(speed);
        }
        public static SourcePoint Advance(SourcePoint point,double speed,double yaw,double dt)=>point+new SourcePoint(Math.Sin(yaw)*speed*dt,0,Math.Cos(yaw)*speed*dt);
        public static bool CanMount(double distance,bool ready,bool passenger,bool house,int floor)=>ready&&!passenger&&!house&&floor==0&&distance<=RideDistance;
        public static bool CanExit(double speed)=>Math.Abs(speed)<ExitSpeed;
        public static SourcePoint[] LinkPoints(SourcePoint lowerPlatformRelative)=>new[]{
            lowerPlatformRelative,new SourcePoint(lowerPlatformRelative.X,-4.6,lowerPlatformRelative.Z),
            new SourcePoint(22,-4.6,lowerPlatformRelative.Z),new SourcePoint(22,-4.6,-12),
            new SourcePoint(0,-4.6,-12),new SourcePoint(0,-4.6,0),new SourcePoint(0,0,0)};
        // Exact tv/iv path by cumulative segment length, outbound direction reversed.
        public static SourcePoint Path(SourcePoint[] points,double fraction){
            if(points.Length<2)throw new ArgumentException("Need source transfer route");
            double length=0;for(int i=1;i<points.Length;i++)length+=(points[i]-points[i-1]).Length;
            double distance=Clamp(fraction,0,1)*length;
            for(int i=1;i<points.Length;i++){double len=(points[i]-points[i-1]).Length;if(distance<=len||i==points.Length-1)return SourcePoint.Lerp(points[i-1],points[i],len==0?0:Math.Min(1,distance/len));distance-=len;}
            return points[points.Length-1];
        }
        public static double LinkProgress(double age,bool inbound){double fraction=Smooth(age/ShuttleSeconds);return inbound?fraction:1-fraction;}
        public static double LinkYaw(double heading,double fraction)=>heading*(1-Smooth(fraction/.15));
        public static double LiftLevel(double age,bool descending)=>descending?UpperLevel+(LowerLevel-UpperLevel)*Smooth(age/LiftSeconds):LowerLevel+(UpperLevel-LowerLevel)*Smooth(age/LiftSeconds);
        public static bool CaptureAllowed(double distance,double localZ,bool armed)=>armed&&distance<=2&&Math.Abs(localZ-.82)<=1.45;
    }
}
