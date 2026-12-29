using System;
namespace World159.U04 {
    // Port of Stage207's HA, SA, RA and Ni source functions, in original garage-local units.
    // Pure C#; no Unity dependency. Local +Z in this class is original world +Z, reflected at Unity boundary.
    public enum FloorKind { Undefined, Blocked, Floor }
    public enum LiftPhase { Idle, Closing, Moving, Opening }
    public struct FloorResult {
        public FloorKind Kind;
        public double Height;
        public FloorResult(FloorKind kind,double height=0){Kind=kind;Height=height;}
    }
    public sealed class GarageState {
        public double WalkFloor, PassengerY, From, To, T=1, Door=1, Clock;
        public bool InPassenger, AtHouse;
        public string ParkingState="ready";
        public LiftPhase Phase=LiftPhase.Idle;
        // Explicit initial-position reset, not an alternate route between scenes.
        public void ResetSpawn(){
            WalkFloor=PassengerY=From=To=Clock=0;T=Door=1;
            InPassenger=AtHouse=false;Phase=LiftPhase.Idle;
        }
    }
    public static class GarageRules {
        public const double HouseLevel=6.106, Radius=.2, WalkSpeed=1.85, RunSpeed=5.0, JumpPeak=1.05, JumpDuration=1.08;
        static FloorResult Blocked=>new FloorResult(FloorKind.Blocked);
        static FloorResult Undefined=>new FloorResult(FloorKind.Undefined);
        static FloorResult Floor(double y)=>new FloorResult(FloorKind.Floor,y);
        static bool Between(double x,double min,double max)=>x>=min&&x<=max;
        public static FloorResult GarageFloor(GarageState s,double g,double y,double w) {
            double z=s.WalkFloor;
            if(Math.Abs(y-z)>.85||s.InPassenger)return Blocked;
            if(z!=0)return Math.Abs(g)<=3.15&&Between(w,44.25,49.65)?Floor(z):Blocked;
            if(Math.Abs(g-2.8)<.86&&Math.Abs(w-7.15)<.75)return Blocked;
            bool platform=Between(w,-7.7,4.2)&&Math.Abs(g)<=9.1, gallery=Between(w,4.2,49.65)&&Math.Abs(g)<=5.65;
            if(!platform&&!gallery)return Blocked;
            if(w>49.3&&Math.Abs(g)>1.95)return Blocked;
            if(platform&&Math.Abs(g)<4.2&&Math.Abs(w)<4.2) {
                if(s.ParkingState!="ready"&&s.ParkingState!="parked")return Blocked;
                if(s.ParkingState=="ready"&&Math.Abs(g)<1.55&&Math.Abs(w)<3.2)return Blocked;
            }
            return Floor(0);
        }
        public static bool DoorReady(GarageState s,double level)=>s.Phase==LiftPhase.Idle&&s.Door>.97&&Math.Abs(s.PassengerY-level)<.04;
        public static FloorResult PassengerFloor(GarageState s,double g,double y,double w) {
            double z=s.InPassenger?s.PassengerY:s.AtHouse?HouseLevel:s.WalkFloor;
            bool top=Math.Abs(z-HouseLevel)<.04;
            if(Math.Abs(y-z)>.85)return Undefined;
            if(s.InPassenger) {
                if(s.Phase!=LiftPhase.Idle)return Blocked;
                bool cabin=Math.Abs(g)<=.8&&Between(w,50.34,53.65);
                bool door=DoorReady(s,z)&&Math.Abs(g)<=.49&&(top?Between(w,53.55,55.6):Between(w,48.95,50.45));
                return cabin||door?Floor(z):Blocked;
            }
            return (top?Between(w,53.55,55.65):Between(w,49.25,50.55))&&Math.Abs(g)<=.75&&Math.Abs(g)<=.49&&DoorReady(s,z)?Floor(z):Undefined;
        }
        public static FloorResult Ground(GarageState s,double g,double y,double w) {
            var elevator=PassengerFloor(s,g,y,w);
            return elevator.Kind!=FloorKind.Undefined?elevator:GarageFloor(s,g,y,w);
        }
        public static bool RequestLift(GarageState s,double dest) {
            if(!s.InPassenger||s.Phase!=LiftPhase.Idle||!(dest==HouseLevel||dest==0||dest==-12||dest==-20)||Math.Abs(dest-s.PassengerY)<.01)return false;
            s.From=s.PassengerY;s.To=dest;s.Clock=0;s.T=0;s.Phase=LiftPhase.Closing;return true;
        }
        public static void TickLift(GarageState s,double dt) {
            if(dt<0||double.IsNaN(dt)||double.IsInfinity(dt))throw new ArgumentException("Invalid physics step");
            switch(s.Phase) {
                case LiftPhase.Closing:s.Clock+=dt;s.Door=Math.Max(0,1-s.Clock/.65);if(s.Door<=0){s.Phase=LiftPhase.Moving;s.T=0;}break;
                case LiftPhase.Moving:s.T=Math.Min(1,s.T+dt/Math.Max(2,Math.Abs(s.To-s.From)/3));double t=s.T;s.PassengerY=s.From+(s.To-s.From)*t*t*(3-2*t);if(t>=1){s.Phase=LiftPhase.Opening;s.Clock=0;}break;
                case LiftPhase.Opening:s.Clock+=dt;s.Door=Math.Min(1,s.Clock/.65);if(s.Door>=1)s.Phase=LiftPhase.Idle;break;
            }
        }
        public static double Speed(double magnitude,bool run,bool standing,double crouch,double prone) {
            if(magnitude<=.10)return 0;
            magnitude=Math.Min(1,magnitude);
            return (run&&standing?RunSpeed:WalkSpeed)*(run?magnitude:Math.Max(0,(magnitude-.10)/.90))*Math.Max(.24,1-.44*crouch-.74*prone);
        }
        public static double JumpHeight(double elapsed) {
            double t=Math.Max(0,Math.Min(1,elapsed/JumpDuration)),u=Math.Max(0,Math.Min(1,(t-.19)/.60));return 4*JumpPeak*u*(1-u);
        }
        public static double Smooth(double dt,bool moving)=>1-Math.Exp(-dt*(moving?23:32));
    }
}
