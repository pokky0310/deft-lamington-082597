using System;
using UnityEngine;
using World159.U05;
using World159.U04;
namespace World159.U07 {
    // Native movement adapter. Source laws + conservative captured-world collision and landing gates.
    public sealed class World159U07Vehicle : MonoBehaviour {
        public World159U07Rig rig;World159WaterGrid water;World159.U09.MarineGrid marineWater;Transform car;
        NexusMode target=NexusMode.Land;
        double flight,flightStart,flightEnd,vertical,clock,landingY,landingStartY,roll,pitch;
        bool landing,seaLaunch,surfacing; float liftInput;
        readonly RaycastHit[] hits=new RaycastHit[64];
        public bool Ready{get;private set;}public bool BuildingCollision=true;
        public bool Special=>Ready&&(target!=NexusMode.Land||landing||rig.State.Progress<1);
        public bool Transforming=>Ready&&rig.State.Progress<.999999;
        public NexusMode Mode=>target;
        public double FlightFraction=>flight;
        public string ModeLabel=>Transforming?"変形 "+Mathf.RoundToInt((float)rig.State.Progress*100)+"%":target==NexusMode.Air?"飛行":target==NexusMode.Sea?"海上":target==NexusMode.Dive?"潜航":"陸上";
        public string Status{get;private set;}="";
        public bool VerticalControl=>Ready&&(target==NexusMode.Air||target==NexusMode.Dive);
        public double Depth{get;private set;}
        public void Initialize(GameObject vehicle){
            try{car=vehicle.transform;if(!rig)rig=vehicle.GetComponent<World159U07Rig>();if(!rig)throw new InvalidOperationException("NEXUS full rig missing");rig.Initialize();
                var asset=Resources.Load<TextAsset>("World159/U07/water-grid");if(!asset)throw new InvalidOperationException("Original water sample missing");water=new World159WaterGrid(asset.bytes);Ready=water.WetSamples==22586;if(!Ready)throw new InvalidOperationException("Water sample inventory mismatch");
            }catch(Exception e){Ready=false;Status="変形データを確認できません";Debug.LogException(e);}
        }
        public void ResetGaragePose(){
            target=NexusMode.Land;flight=flightStart=flightEnd=vertical=landingY=landingStartY=roll=pitch=Depth=0;
            landing=seaLaunch=surfacing=false;liftInput=0;Status="";
            if(rig&&rig.Ready)rig.ResetGaragePose();
        }
        public void SetLift(float value){liftInput=Mathf.Clamp(value,-1,1);}
        public void Visual(float dt,bool park){
            if(!Ready)return;clock+=dt;rig.Tick(target,dt,park);
            flight=flightStart+(flightEnd-flightStart)*NexusMorph.Smooth(rig.State.Progress);
            if(!Transforming){flight=flightEnd;seaLaunch=false;}
        }
        void Change(NexusMode mode){
            flightStart=flight;flightEnd=mode==NexusMode.Air?1:0;target=mode;rig.Tick(mode,0,false);
        }
        static Quaternion Rotation(double yaw)=>Quaternion.Euler(0,(float)(-yaw*Mathf.Rad2Deg),0);
        public void BindMarineWater(World159.U09.MarineGrid grid){marineWater=grid;}
        bool Hull(Vector3 p,double yaw,out WaterSample w)=>marineWater!=null?marineWater.Hull(p.x,-p.z,yaw,out w):water.Hull(p.x,-p.z,yaw,out w);
        bool Sample(double x,double z,out WaterSample w){if(marineWater==null)return water.Sample(x,z,out w);if(marineWater.Sample(x,z,out var a)){w=a.Legacy;return true;}w=default;return false;}
        // Captured road/terrain collider floor. No fabricated landing platform.
        bool Floor(Vector3 p,out float height){
            float top=Mathf.Max(185,p.y+8);int n=Physics.RaycastNonAlloc(new Vector3(p.x,top,p.z),Vector3.down,hits,top+20,World159U05World.RoadMask,QueryTriggerInteraction.Ignore);
            height=float.NegativeInfinity;for(int i=0;i<n;i++){var h=hits[i];if(h.normal.y>.35f&&h.point.y<=p.y+1.5f)height=Mathf.Max(height,h.point.y);}return !float.IsNegativeInfinity(height);
        }
        bool LandingSurface(Vector3 p,double yaw,out float height){
            height=float.NegativeInfinity;Vector3[] offsets={new Vector3(-.72f,0,-1.18f),new Vector3(.72f,0,-1.18f),new Vector3(-.72f,0,1.16f),new Vector3(.72f,0,1.16f)};
            float low=float.PositiveInfinity;foreach(var o in offsets){if(!Floor(p+Rotation(yaw)*o,out float h))return false;height=Mathf.Max(height,h);low=Mathf.Min(low,h);}return height-low<.9f;
        }
        bool Blocked(Vector3 before,Vector3 after,double yaw,bool aerial){
            Vector3 d=after-before;float len=d.magnitude;if(len<.0001f)return false;
            var half=aerial?new Vector3(2.4f,.72f,2.4f):new Vector3(2.51f,.7f,2.51f);
            return Physics.BoxCast(before+Vector3.up*.55f,half,d/len,Rotation(yaw),len,(BuildingCollision?World159U05World.ObstacleMask:0)|ResidencePhysics.ObstacleMask,QueryTriggerInteraction.Ignore);
        }
        public bool FlightToggle(double speed,double yaw){
            if(!Ready||Transforming||landing){Status="変形完了までお待ちください";return false;}
            if(target==NexusMode.Dive){Status="先に水面へ浮上してください";return false;}
            if(target==NexusMode.Air){
                if(Math.Abs(speed)>8){Status="減速してから着陸してください";return false;}
                var p=car.position;
                if(Hull(p,yaw,out var w)&&p.y<=w.surface+3.4&&(!Floor(p,out var floor)||floor<=w.surface+1)){
                    landing=false;vertical=0;Change(NexusMode.Sea);Status="海面へ着水";return true;
                }
                if(!LandingSurface(p,yaw,out float h)||p.y-h>4.5){Status="走行可能な地面近くまで降下してください";return false;}
                landing=true;landingStartY=p.y;landingY=h+.69;vertical=0;Change(NexusMode.Land);Status="着陸中";return true;
            }
            seaLaunch=target==NexusMode.Sea;vertical=Math.Max(0,vertical);Change(NexusMode.Air);Status="飛行形態へ変形";return true;
        }
        public bool SeaToggle(double speed,double yaw){
            if(!Ready||Transforming||landing){Status="変形完了までお待ちください";return false;}
            if(target==NexusMode.Dive){Status="浮上してから海上モードを解除してください";return false;}
            if(target==NexusMode.Air){if(!Hull(car.position,yaw,out var w)||car.position.y>w.surface+3.4||Math.Abs(speed)>8){Status="水面近くへ降下・減速してください";return false;}Change(NexusMode.Sea);vertical=0;Status="海面へ着水";return true;}
            if(target==NexusMode.Sea){if(Hull(car.position,yaw,out _)){Status="岸へ進むか、飛行で陸上に戻ってください";return false;}
                if(!LandingSurface(car.position,yaw,out float h)){Status="走行可能な岸へ移動してください";return false;}
                landing=true;landingStartY=car.position.y;landingY=h+.69;Change(NexusMode.Land);Status="陸上形態へ戻る";return true;}
            if(!Hull(car.position,yaw,out var wet)||wet.Depth<.4||car.position.y>wet.surface+2){Status="水面近くで海上モードに切替できます";return false;}
            Change(NexusMode.Sea);vertical=0;Status="海上モード";return true;
        }
        public bool DiveToggle(double speed,double yaw){
            if(!Ready||Transforming||landing)return false;
            if(target==NexusMode.Dive){surfacing=true;Status="水面まで浮上中";return true;}
            if(target!=NexusMode.Sea||!Hull(car.position,yaw,out var w)||w.Depth<NexusMorph.EffectiveRadius+.7||car.position.y>w.surface+1.12){Status="十分な水深の海上で潜航できます";return false;}
            vertical=0;surfacing=false;Change(NexusMode.Dive);Status="潜航形態へ変形";return true;
        }
        public void Move(float dt,Vector2 input,bool brake,ref double speed,ref double yaw){
            if(!Ready||!Special)return;
            if(landing){speed=0;var p=car.position;p.y=(float)(landingStartY+(landingY-landingStartY)*NexusMorph.Smooth(rig.State.Progress));car.SetPositionAndRotation(p,Rotation(yaw));if(!Transforming){landing=false;vertical=roll=pitch=0;Status="陸上モード";}return;}
            int n=Mathf.Max(1,Mathf.CeilToInt(dt/(1f/60f)));double step=dt/n;
            for(int k=0;k<n;k++){
                var p=car.position;double oldYaw=yaw;
                speed=NexusMotion.Speed(speed,DrivingRules.Pedal(input.y),flight,target,brake,step);
                double newYaw=yaw+NexusMotion.Turn(speed,DrivingRules.Pedal(input.x),flight,target,step);
                Vector3 next=p+new Vector3((float)(Math.Sin(newYaw)*speed*step),0,(float)(-Math.Cos(newYaw)*speed*step));
                if(target==NexusMode.Air){
                    // Source NEXUS rotation clearance: base .69 -> flight 1.82. Preserve terrain mesh query;
                    // if geometry is not yet loaded, prevent descent below an independently safe clearance.
                    var hasFloor=Floor(next,out float ground);bool wet=Sample(next.x,-next.z,out var w);
                    double floor=hasFloor?ground:wet?w.surface:Math.Max(0,p.y-1.82);
                    if(wet&&hasFloor)floor=Math.Max(ground,w.surface);
                    if(seaLaunch){vertical=Math.Max(0,vertical)+(4.8*Math.Sin(rig.State.Progress*Math.PI)+1.2)*step;}
                    vertical=NexusMotion.LiftVelocity(vertical,liftInput,step);
                    next.y=(float)NexusMotion.AirHeight(p.y,vertical,flight,step,floor,180);
                    if(seaLaunch&&wet)next.y=Mathf.Max(next.y,(float)(w.surface+.52));
                    if(next.y<=floor+.69+1.13*flight+.001&&vertical<0)vertical=0;
                    if(!hasFloor&&!wet&&liftInput<0){next.y=Mathf.Max(next.y,p.y);vertical=Math.Max(0,vertical);Status="地形読み込み範囲へ移動して降下してください";}
                    else Status="飛行モード";
                    // Bounded to the original capture coverage, not infinite empty space.
                    if(next.x< -2447||next.x>3097||next.z< -1677||next.z>1767){next.x=p.x;next.z=p.z;speed=0;Status="元の取得済みマップ範囲まで";}
                    roll+=(NexusMorph.Clamp(-.115*input.x,-.36,.36)*flight-roll)*(1-Math.Exp(-8*step));pitch+=(-.006*vertical*flight-pitch)*(1-Math.Exp(-8*step));
                }else{
                    if(!Hull(next,newYaw,out var w)||w.Depth<.4){
                        // Only transition to land on real captured road/terrain at low speed, otherwise hold shoreline.
                        if(target==NexusMode.Sea&&Math.Abs(speed)<=4&&LandingSurface(next,newYaw,out float shore)&&Math.Abs(shore+.69-p.y)<1.3f&&!Blocked(p,next,newYaw,false)){
                            car.position=next;yaw=newYaw;landing=true;landingStartY=p.y;landingY=shore+.69;Change(NexusMode.Land);speed=0;vertical=0;Status="岸へ上陸";return;
                        }
                        next=p;newYaw=oldYaw;speed=0;Status="水深または取得範囲の境界";
                        if(!Hull(p,yaw,out w))break;
                    }
                    Depth=Math.Max(0,w.surface-p.y);
                    if(target==NexusMode.Dive){
                        double diveLift=surfacing?1:liftInput;vertical=NexusMotion.DiveVelocity(vertical,diveLift,step);next.y=(float)NexusMotion.DiveHeight(p.y,vertical,w,step);
                        if(diveLift>0&&next.y>=w.surface+.609){surfacing=false;Change(NexusMode.Sea);vertical=0;Status="海面へ浮上";}
                        else Status="潜航 "+Depth.ToString("0.0")+" m";
                        roll+=(-.019*input.x-roll)*(1-Math.Exp(-8*step));pitch+=(-.062*vertical-pitch)*(1-Math.Exp(-8*step));
                    }else{
                        vertical=NexusMotion.FloatVelocity(p.y,vertical,w.surface,clock,step);next.y=(float)NexusMotion.FloatHeight(p.y,vertical,w,step);
                        roll+=(.023*Math.Sin(2.1*clock)-.019*input.x-roll)*(1-Math.Exp(-8*step));pitch+=(.016*Math.Sin(1.9*clock)-pitch)*(1-Math.Exp(-8*step));Status="海上モード";
                    }
                }
                if(Blocked(p,next,newYaw,target==NexusMode.Air)){speed=0;vertical=0;Status="障害物";break;}
                yaw=newYaw;car.SetPositionAndRotation(next,Rotation(yaw)*Quaternion.Euler((float)(-pitch*Mathf.Rad2Deg),0,(float)(-roll*Mathf.Rad2Deg)));
            }
        }
        public bool Rotate(double yaw){
            if(!Special)return false;if(target==NexusMode.Sea||target==NexusMode.Dive){if(!Hull(car.position,yaw,out _))return false;}car.rotation=Rotation(yaw);return true;
        }
    }
}
