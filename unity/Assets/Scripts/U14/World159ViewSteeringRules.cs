using System;
namespace World159.U14 {
    // Source Stage207 fT/RT, VT, KT, pointer branch, and damped heading update.
    // Touch is an opt-in native adaptation of the source desktop gesture.
    public sealed class ViewSteeringState {
        public double? TargetYaw {get;private set;}
        public double Pitch {get;private set;}
        public double TurnRate {get;private set;}
        public double Lift {get;private set;}
        public double X {get;private set;}
        public double Y {get;private set;}
        public bool Vertical {get;private set;}
        public static double Wrap(double a)=>Math.Atan2(Math.Sin(a),Math.Cos(a));
        static double Clamp(double a,double lo,double hi)=>Math.Min(hi,Math.Max(lo,a));
        public void Reset(){TargetYaw=null;Pitch=TurnRate=0;Release();}
        public void Release(){Lift=X=Y=0;Vertical=false;}
        public void Drag(double dx,double dy,double currentYaw,double sensitivity,double pitchGain,double deadzone,bool invertX,bool invertY,bool touch,double width){
            double d=Clamp(sensitivity,1,20)*(touch?Math.PI/(6*Math.Max(360,width)):.00115);
            double w=dx*(invertX?-1:1),z=dy*(invertY?-1:1);
            TargetYaw=Wrap((TargetYaw??currentYaw)-w*d);
            double a=.7*d*Clamp(pitchGain,20,100)/100;
            Pitch=Clamp(Pitch+z*a,-.64,.64);X+=w;Y+=z;
            double p=Math.Abs(Y),n=Clamp(deadzone,6,42);
            if(!Vertical&&p>=n&&p>.8*Math.Abs(X))Vertical=true;
            if(Vertical)Lift=-Math.Sign(Y)*Math.Min(1,Math.Max(0,p-n)*a/.4);
        }
        public void TrackManual(double delta){if(TargetYaw.HasValue)TargetYaw=Wrap(TargetYaw.Value+delta);}
        public double Step(double currentYaw,double rateLimit,double dt){
            if(!TargetYaw.HasValue||dt<=0)return currentYaw;
            double z=Wrap(TargetYaw.Value-currentYaw),t=Clamp(11*z,-rateLimit,rateLimit);
            TurnRate+=(t-TurnRate)*(1-Math.Exp(-24*dt));
            double j=Math.Sign(z)*Math.Min(Math.Abs(z),Math.Max(0,Math.Sign(z)*TurnRate)*dt);
            return Wrap(currentYaw+j);
        }
        public static double Rate(string mode)=>mode=="air"?4.25:mode=="sea"?3.8:mode=="dive"?4.35:4.1;
        public double ResolveLift(double explicitLift,bool explicitHeld)=>explicitHeld?Clamp(explicitLift,-1,1):Lift;
    }
}
