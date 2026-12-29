using System;
using System.Linq;
using UnityEngine;
using World159.U04;
using World159.U07;
namespace World159.U05 {
    // This is an additive native vehicle slice. Land vehicle only; other morphs and AI are not ported here.
    public sealed class World159U05Driving : MonoBehaviour {
        public enum DrivePhase {Garage,LinkOut,Ascending,Outside,Capture,Descending,LinkIn}
        public World159U05World world;public GameObject car;
        public World159.U06.World159U06Traffic traffic;
        public World159.U07.World159U07Vehicle morph;public World159.U10.World159U10Fleet fleet;
        readonly World159.U14.ViewSteeringState viewSteering=new World159.U14.ViewSteeringState();
        public World159.U14.ViewSteeringState ViewSteering=>viewSteering;
        NexusMode steeringMode;bool steeringModeKnown;
        public bool CanViewSteer=>Mounted&&Outdoor&&MorphAvailable&&!morph.Transforming&&morph.Special&&morph.Mode!=NexusMode.Land;
        public bool ViewSteeringActive=>CanViewSteer&&viewSteering.TargetYaw.HasValue;
        public void ResetViewSteering(){viewSteering.Reset();steeringModeKnown=false;}
        public void SyncViewSteering(bool enabled){
            if(!enabled||!CanViewSteer){ResetViewSteering();return;}
            if(!steeringModeKnown||steeringMode!=morph.Mode){viewSteering.Reset();steeringMode=morph.Mode;steeringModeKnown=true;}
        }
        public bool LandDriving=>!MorphAvailable||!morph.Special;
        public bool MorphAvailable=>morph&&morph.Ready&&(!fleet||fleet.IsNexus);
        public void LiftInput(float v){if(morph)morph.SetLift(v);}
        public void ToggleFlight(){if(!Mounted||!Outdoor||!MorphAvailable){Status="地上へ出庫後に変形できます";return;}morph.FlightToggle(Speed,yaw);Status=morph.Status;}
        public void ToggleSea(){if(!Mounted||!Outdoor||!MorphAvailable){Status="地上へ出庫後に変形できます";return;}morph.SeaToggle(Speed,yaw);Status=morph.Status;}
        public void ToggleDive(){if(Mounted&&Outdoor&&MorphAvailable){morph.DiveToggle(Speed,yaw);Status=morph.Status;}}
        
        public DrivePhase Phase{get;private set;}
        public bool Mounted{get;private set;}
        public bool BuildingCollision{get;private set;}=true;public int CollisionHits{get;private set;}public string LastCollision{get;private set;}="なし";
        public void SetBuildingCollision(bool enabled){BuildingCollision=enabled;if(morph)morph.BuildingCollision=enabled;}
        public bool Outdoor=>Phase==DrivePhase.Outside;
        public bool Transferring=>Phase!=DrivePhase.Garage&&Phase!=DrivePhase.Outside;
        public bool WantsResidence=>Mounted||Phase!=DrivePhase.Garage;
        public bool ExteriorVisible=>Phase==DrivePhase.Ascending||Phase==DrivePhase.Outside||Phase==DrivePhase.Capture||Phase==DrivePhase.Descending;
        public double Speed{get;private set;}
        public double SourceYaw=>yaw; public event Action LandCollision;
        public string Status{get;private set;}="";
        public bool ReadyToDepart=>world&&world.CoreReady&&transfer!=null&&transfer.liftParts!=null;
        double yaw,heading,age,activeLift=DrivingRules.LowerLevel;
        bool armed,initialized;
        SourcePoint origin,lower,upper,captureStart;
        MechanicsData mechanics;World159U05Transfer transfer;
        readonly RaycastHit[] hits=new RaycastHit[64];readonly float[] wheelHeights=new float[4];
        static SourcePoint Source(Vector3 p)=>new SourcePoint(p.x,p.y,-p.z);
        static Vector3 Mirror(SourcePoint p)=>new Vector3((float)p.X,(float)p.Y,(float)-p.Z);
        static Quaternion Rotation(double yaw)=>Quaternion.Euler(0,(float)(-yaw*Mathf.Rad2Deg),0);
        public void Initialize(GameObject vehicle,MechanicsData data){
            if(initialized)return;mechanics=data;car=vehicle;
            world=world?world:gameObject.AddComponent<World159U05World>();world.Initialize();
            var house=MechanicsData.Matrix(data.houseMatrix);Vector3 bottom=house.MultiplyPoint3x4(new Vector3(41.5f,7f,(float)DrivingRules.LowerLevel));
            Vector3 top=house.MultiplyPoint3x4(new Vector3(41.5f,7f,(float)DrivingRules.UpperLevel));
            lower=new SourcePoint(bottom.x,bottom.y,bottom.z);upper=new SourcePoint(top.x,top.y,top.z);origin=Source(data.GarageOrigin);
            var node=new GameObject("Original B1 vehicle transfer");transfer=node.AddComponent<World159U05Transfer>();transfer.Build(DrivingRules.LinkPoints(lower-origin),data.GarageOrigin);
            yaw=heading=-Math.PI/2;Phase=DrivePhase.Garage;
            if(morph)morph.Initialize(car);initialized=true;
        }
        public void BindResidence(GameObject residence){
            if(!initialized||!residence)return;
            var binding=residence.GetComponent<World159SourceBindings>();
            string[] names={"V68_lift_split_deck","V68_lift_platform_base","V72_H_inlay"};
            var parts=names.Select(n=>binding.entries.Single(e=>e.originalName==n).node).ToArray();transfer.BindLift(parts);transfer.Lift(activeLift);
        }
        public bool Toggle(Vector3 feet,GarageState garage,out Vector3 exit){
            exit=feet;if(!initialized||Transferring||fleet&&!fleet.CanRide)return false;
            if(Mounted){
                if(!LandDriving){Status="陸上モードに戻してから下車してください";return false;}
                if(!DrivingRules.CanExit(Speed)){Status="停止してから下車してください";return false;}
                if(Phase==DrivePhase.Garage){exit=mechanics.GarageOrigin+new Vector3(2.5f,0,.6f);}
                else {
                    // Source rig.localToWorld(-1.5,-.69,0), with a real captured surface check.
                    Vector3 side=car.transform.TransformPoint(new Vector3(-1.5f,-.69f,0));
                    if(!Ground(side+Vector3.up*.7f,out float y)){Status="足元の安全な場所で下車してください";return false;}
                    exit=new Vector3(side.x,y,side.z);
                }
                Mounted=false;Speed=0;Status="下車";return true;
            }
            double distance=Vector3.Distance(feet,car.transform.position);
            bool allowed=Outdoor?distance<=DrivingRules.RideDistance:DrivingRules.CanMount(distance,garage.ParkingState=="ready",garage.InPassenger,garage.AtHouse,(int)garage.WalkFloor);
            if(!allowed){Status="車両の近くで乗車してください";return false;}
            Mounted=true;Speed=0;Status="乗車";
            if(Phase==DrivePhase.Garage){world.RequestCore();heading=yaw;Status="出庫ルートを準備中";}
            return true;
        }
        // Original spawn145 returns the player and current car to B1. Do not interrupt fleet transactions.
        public bool CanResetToSpawn=>initialized&&(!fleet||fleet.CanRide&&!fleet.MenuOpen&&!fleet.Following);
        public bool ResetToSpawn(){
            if(!CanResetToSpawn)return false;
            ResetViewSteering();Speed=age=0;yaw=heading=-Math.PI/2;armed=false;
            Phase=DrivePhase.Garage;Mounted=false;activeLift=DrivingRules.LowerLevel;
            if(morph)morph.ResetGaragePose();
            transfer.gameObject.SetActive(false);transfer.Lift(activeLift);
            car.transform.SetPositionAndRotation(mechanics.CarSpawn,mechanics.CarRotation);car.SetActive(true);
            world.Visible(false);Status="初期位置へ戻りました";return true;
        }
        public void ResetGaragePose(){if(Phase!=DrivePhase.Garage||Mounted||!initialized)return;Speed=0;yaw=heading=-Math.PI/2;car.transform.SetPositionAndRotation(mechanics.CarSpawn,mechanics.CarRotation);}
        public bool Depart(){
            if(!Mounted||Phase!=DrivePhase.Garage)return false;
            if(!ReadyToDepart){Status=world.Error??"出庫ルートを読み込み中";return false;}
            heading=yaw;age=0;Speed=0;Phase=DrivePhase.LinkOut;
            transfer.gameObject.SetActive(true);Status="車両搬送中";return true;
        }
        void SetCar(SourcePoint point,double angle){car.transform.SetPositionAndRotation(Mirror(point),Rotation(angle));}
        SourcePoint AtLevel(double level)=>new SourcePoint(lower.X,lower.Y+(level-DrivingRules.LowerLevel),lower.Z);
        void Transfer(float dt){
            age+=dt;
            if(Phase==DrivePhase.LinkOut||Phase==DrivePhase.LinkIn){
                bool inbound=Phase==DrivePhase.LinkIn;double w=DrivingRules.LinkProgress(age,inbound);
                var p=origin+transfer.Sample(w);SetCar(p+new SourcePoint(0,DrivingRules.CarGroundOffset,0),DrivingRules.LinkYaw(heading,w));
                Status="車両搬送 "+Mathf.RoundToInt((float)Math.Min(1,age/DrivingRules.ShuttleSeconds)*100)+"%";
                if(age>=DrivingRules.ShuttleSeconds){
                    age=0;transfer.gameObject.SetActive(false);
                    if(inbound){Phase=DrivePhase.Garage;yaw=heading;car.transform.SetPositionAndRotation(mechanics.CarSpawn,mechanics.CarRotation);yaw=-Math.PI/2;Status="B1 到着";}
                    else{Phase=DrivePhase.Ascending;activeLift=DrivingRules.LowerLevel;transfer.Lift(activeLift);world.Visible(true);Status="地上へ上昇中";}
                }
            }else if(Phase==DrivePhase.Capture){
                SetCar(SourcePoint.Lerp(captureStart,upper+new SourcePoint(0,.69,0),DrivingRules.Smooth(age/DrivingRules.CaptureSeconds)),heading);
                if(age>=DrivingRules.CaptureSeconds){Phase=DrivePhase.Descending;age=0;activeLift=DrivingRules.UpperLevel;}
            }else{
                bool descending=Phase==DrivePhase.Descending;activeLift=DrivingRules.LiftLevel(age,descending);transfer.Lift(activeLift);
                SetCar(AtLevel(activeLift)+new SourcePoint(0,.69,0),heading);
                Status=descending?"地下へ降下中":"地上へ上昇中";
                if(age>=DrivingRules.LiftSeconds){age=0;
                    if(descending){Phase=DrivePhase.LinkIn;world.Visible(false);transfer.gameObject.SetActive(true);}
                    else{Phase=DrivePhase.Outside;armed=false;yaw=heading;Status="市街地へ走行";}
                }
            }
        }
        bool Ground(Vector3 position,out float height){
            int n=Physics.RaycastNonAlloc(position+Vector3.up*12,Vector3.down,hits,24,World159U05World.RoadMask,QueryTriggerInteraction.Ignore);
            height=float.NegativeInfinity;
            for(int i=0;i<n;i++){var h=hits[i];if(h.normal.y>.35f&&h.point.y<=position.y+1.4f&&h.point.y>=position.y-2.8f)height=Mathf.Max(height,h.point.y);}
            return !float.IsNegativeInfinity(height);
        }
        // Actual original wheel ground sample locations fw. Unity uses original road triangles.
        static readonly Vector3[] Feet={new Vector3(-.72f,.65f,-1.18f),new Vector3(.72f,.65f,-1.18f),new Vector3(-.72f,.65f,1.16f),new Vector3(.72f,.65f,1.16f)};
        bool WheelGround(Vector3 position,Quaternion rotation,out float avg,out float front,out float rear,out float left,out float right){
            var y=wheelHeights;int count=0;float sum=0;
            for(int i=0;i<4;i++){var point=position+rotation*Feet[i];if(Ground(point,out float h)){y[i]=h+.69f;sum+=y[i];count++;}else y[i]=float.NaN;}
            avg=count>0?sum/count:position.y;float val=avg;
            float Mean(int i,int j){float a=y[i],b=y[j];return float.IsNaN(a)?float.IsNaN(b)?val:b:float.IsNaN(b)?a:(a+b)/2;}
            front=Mean(0,1);rear=Mean(2,3);left=Mean(0,2);right=Mean(1,3);return count>0;
        }
        bool Obstacle(Vector3 from,Vector3 to,Quaternion rot){
            Vector3 d=to-from;float distance=d.magnitude;
            if(traffic&&traffic.Blocks(from,to,rot)){LastCollision="CPU車両";return true;}
            if(distance<.0001f)return false;
            int mask=ResidencePhysics.ObstacleMask|(BuildingCollision?World159U05World.ObstacleMask:0);
            float halfW=fleet?Mathf.Clamp(fleet.VehicleWidth*.5f,.4f,4):1.09f,halfL=fleet?Mathf.Clamp(fleet.VehicleLength*.5f,.7f,8):2.275f;
            if(Physics.BoxCast(from+Vector3.up*.05f,new Vector3(halfW,.62f,halfL),d/distance,rot,out var hit,distance,mask,QueryTriggerInteraction.Ignore)){LastCollision=hit.collider?hit.collider.name:"障害物";return true;}return false;
        }
        void Drive(float dt,Vector2 move,bool brake){
            int n=Mathf.Max(1,Mathf.CeilToInt(dt/(1f/60f)));float step=dt/n;
            for(int i=0;i<n;i++){
                Speed=DrivingRules.Speed(Speed,DrivingRules.Pedal(move.y),brake,step);
                var old=Source(car.transform.position);double nextYaw=yaw+DrivingRules.YawDelta(Speed,DrivingRules.Pedal(move.x),step);
                var next=DrivingRules.Advance(old,Speed,nextYaw,step);var rotation=Rotation(nextYaw);Vector3 target=Mirror(next);
                if(!WheelGround(target,rotation,out float avg,out float front,out float rear,out float left,out float right)){
                    // Fail closed at uncaptured terrain rather than inventing a ground plane.
                    Speed=0;Status="走行可能な元の路面範囲に戻ってください";break;
                }
                target.y=Mathf.Lerp(target.y,avg,1-Mathf.Exp(-12*step));
                if(Obstacle(car.transform.position,target,rotation)){if(Math.Abs(Speed)>.5){CollisionHits++;LandCollision?.Invoke();}Speed=0;Status="障害物";break;}
                yaw=nextYaw;car.transform.SetPositionAndRotation(target,rotation*Quaternion.Euler(Mathf.Clamp(.16f*(rear-front),-.18f,.18f)*Mathf.Rad2Deg,0,-Mathf.Clamp(.11f*(left-right),-.14f,.14f)*Mathf.Rad2Deg));
                double distance=Math.Sqrt((next.X-upper.X)*(next.X-upper.X)+(next.Z-upper.Z)*(next.Z-upper.Z));
                if(distance>6.5)armed=true;
                if(DrivingRules.CaptureAllowed(distance,next.Y-upper.Y+.13,armed)){
                    captureStart=Source(car.transform.position);heading=yaw;Speed=0;age=0;armed=false;Phase=DrivePhase.Capture;Status="車両固定中";return;
                }
            }
        }
        public bool TryWalk(Vector3 from,Vector3 next,out Vector3 feet){
            feet=from;if(!Outdoor)return false;float y;bool floor=ResidencePhysics.Floor(next,out y);if(!floor)floor=Ground(next+Vector3.up*.4f,out y);if(!floor||Mathf.Abs(y-from.y)>.36f)return false;
            var p=new Vector3(next.x,y,next.z);var delta=p-from;delta.y=0;
            if(delta.magnitude>.001f&&Physics.CapsuleCast(from+Vector3.up*.32f,from+Vector3.up*1.45f,.19f,delta.normalized,delta.magnitude,World159U05World.ObstacleMask|ResidencePhysics.ObstacleMask,QueryTriggerInteraction.Ignore))return false;
            feet=p;return true;
        }
        public void Tick(float dt,Vector2 move,bool brake,Vector3 player){
            if(!initialized)return;world.Tick(Mounted?car.transform.position:player,dt,ExteriorVisible);world.Visible(ExteriorVisible);
            if(MorphAvailable)morph.Visual(dt,!Outdoor);
            if(!Mounted)return;if(Transferring)Transfer(dt);
            else if(Outdoor){
                if(MorphAvailable&&morph.Special){
                    if(ViewSteeringActive){
                        double nextYaw=viewSteering.Step(yaw,World159.U14.ViewSteeringState.Rate(morph.Mode==NexusMode.Air?"air":morph.Mode==NexusMode.Sea?"sea":"dive"),dt);
                        if(morph.Rotate(nextYaw))yaw=nextYaw;
                        move.x*=.35f;
                    }
                    double before=yaw,speed=Speed;morph.Move(dt,move,brake,ref speed,ref yaw);
                    if(ViewSteeringActive)viewSteering.TrackManual(World159.U14.ViewSteeringState.Wrap(yaw-before));Speed=speed;Status=morph.Status;
                }
                else Drive(dt,move,brake);
            }
        }
        public void Look(float horizontal){if(Mounted&&Outdoor){double next=yaw-horizontal*Mathf.Deg2Rad;if(!LandDriving){if(morph.Rotate(next))yaw=next;return;}if(!Obstacle(car.transform.position,car.transform.position+Rotation(next)*Vector3.back*.05f,Rotation(next))){yaw=next;car.transform.rotation=Rotation(yaw);}}}
        public void CameraPose(Camera cam,float pitch,int mode){
            if(!Mounted)return;Vector3 o=car.transform.position;
            if(Phase==DrivePhase.LinkOut||Phase==DrivePhase.LinkIn){cam.transform.position=o+new Vector3(9,5,10);cam.transform.LookAt(o+Vector3.up*.8f);return;}
            Quaternion r=Rotation(yaw);Vector3 forward=r*Vector3.back;
            if(ViewSteeringActive){
                pitch=(float)(((morph.Mode==NexusMode.Dive?.12:.22)-viewSteering.Pitch)*Mathf.Rad2Deg);
                if(mode!=1)forward=Rotation(viewSteering.TargetYaw.Value)*Vector3.back;
            }
            // Preserve U06 garage framing and all non-NEXUS vehicle cameras.
            if(!MorphAvailable||!Outdoor){
                if(mode==1){cam.transform.position=o+r*new Vector3(.35f,1.06f,-.48f);cam.transform.rotation=Quaternion.LookRotation(forward,Vector3.up)*Quaternion.Euler(pitch,0,0);return;}
                Vector3 oldFocus=o+Vector3.up*.5f;Vector3 oldDesired=oldFocus-forward*(mode==2?-5.5f:5.5f)+Vector3.up*2.25f;
                cam.transform.position=oldDesired;cam.transform.LookAt(oldFocus);return;
            }
            var state=morph.rig.State;
            double land=state.Weight(0),air=state.Weight(1),sea=state.Weight(2);
            float assembly=(float)(((NexusMorph.EffectiveRadius-.69)*land+(NexusMorph.EffectiveRadius-1.82)*air+.18*sea)*(1-state.GarageFold*land)+.30*state.GarageFold*land);
            if(mode==1){cam.transform.position=o+r*new Vector3(.17f,.87f+assembly,-.48f);cam.transform.rotation=Quaternion.LookRotation(forward,Vector3.up)*Quaternion.Euler(pitch,0,0);return;}
            float chase=12f+1.5f*(float)air+(state.Progress<1?2f:0f);
            float angle=Mathf.Clamp(pitch+15f,-70f,70f)*Mathf.Deg2Rad;
            Vector3 focus=o+Vector3.up*(.85f+.25f*(.26f+assembly));
            Vector3 desired=focus-forward*((mode==2?-1f:1f)*chase*Mathf.Cos(angle))+Vector3.up*(chase*Mathf.Sin(angle));
            Vector3 offset=desired-focus;float length=offset.magnitude;
            if(length>.01f&&Physics.SphereCast(focus,.15f,offset/length,out var hit,length,World159U05World.ObstacleMask|ResidencePhysics.ObstacleMask,QueryTriggerInteraction.Ignore))
                desired=focus+offset/length*Mathf.Max(.4f,hit.distance-.22f);
            cam.transform.position=desired;cam.transform.LookAt(focus);
        }
        void OnDestroy(){if(transfer)Destroy(transfer.gameObject);}
    }
}
