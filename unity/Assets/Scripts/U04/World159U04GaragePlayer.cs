using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.SceneManagement;
using World159.U05;
namespace World159.U04 {
    // First native gameplay slice: actual B1 gallery, shared elevator and residence entrance.
    // Optional U05 adapter extends the stage without replacing U04 scenes.
    public sealed class World159U04GaragePlayer : MonoBehaviour {
        public GameObject garageRoot,residenceRoot,carRoot,physicsRoot;
        public World159U05Driving driver;public World159.U10.World159U10Fleet parking;public World159.U08.World159U08Activities activities;public World159.U09.World159U09Marine marine;int brakeFinger=-1;bool brakeHeld,modalInput;int lightMode=-1;NativeSceneIndex nativeLighting;
        public string residenceScene="Residence";
        bool residenceLoading;double? pendingDestination;
        public Transform cabin;
        [Serializable] public sealed class Door {public Transform node;public int sign,end;public float level;public bool landing;}
        public Door[] doors;
        readonly Dictionary<int,GameObject> deckRoots=new Dictionary<int,GameObject>();readonly HashSet<int> deckLoading=new HashSet<int>();
        public Camera view;
        public World159.U12.World159NativeSettings settings;
        public bool PlayableReady=>ready;public bool FirstPerson=>viewMode==1;public float CurrentFps=>fps;public float CameraPitch=>pitch;public float CameraYaw=>driver&&driver.Mounted?(float)(-driver.SourceYaw*Mathf.Rad2Deg):yaw;
        public Light[] garageLights,residenceLights;
        MechanicsData source;readonly GarageState state=new GarageState();World159Avatar avatar;
        Vector3 origin,feet,velocity;Transform player;
        float yaw=180,pitch=12.6f,jumpTime=-1,crouch,prone;
        int stance,viewMode;bool ready,run,queuedJump;
        Vector2 move,stickStart,stick;int moveFinger=-1,lookFinger=-1,runFinger=-1,upFinger=-1,downFinger=-1;
        string message="";float messageTime,fpsTime;int frameCount;float fps;
        GUIStyle label,button;Texture2D pixel;
        public Vector3 Feet=>feet;public Vector3 GarageOrigin=>origin;public GarageState State=>state;
        void Start(){
            try{
                source=MechanicsData.Load();origin=source.GarageOrigin;feet=source.Spawn;
                if(garageRoot==null||cabin==null||carRoot==null||view==null)throw new InvalidOperationException("Missing source assembly references");
                garageRoot.SetActive(true);SceneManager.sceneLoaded+=SceneLoaded;
                if(residenceRoot)residenceRoot.SetActive(false);if(physicsRoot)physicsRoot.SetActive(true);
                garageRoot.transform.position=origin;
                carRoot.transform.SetPositionAndRotation(source.CarSpawn,source.CarRotation);
                if(driver){nativeLighting=NativeSceneIndex.Load();driver.Initialize(carRoot,source);if(residenceRoot)driver.BindResidence(residenceRoot);}
                player=new GameObject("Original WORLD159 player").transform;player.position=feet;player.rotation=Quaternion.Euler(0,yaw,0);
                avatar=new World159Avatar("male",player);
                view.fieldOfView=source.cameraFov;view.nearClipPlane=Mathf.Max(.04f,source.cameraNear);view.farClipPlane=180;
                Application.targetFrameRate=60;QualitySettings.vSyncCount=0;Screen.orientation=ScreenOrientation.LandscapeLeft;
                PoseLift();ready=true;SetAreaLighting(false);
                // The source starts at the relative location (2.8,0,4.95), not in a generic house.
                if(Vector3.Distance(feet,origin+new Vector3(2.8f,0,-4.95f))>.01f)throw new InvalidOperationException("Original spawn mismatch");
                Debug.Log("U04_NATIVE_STARTED: original garage scene, avatar and player spawn. Runtime parity requires physical-device tests.");
            }catch(Exception e){ready=false;Debug.LogException(e);message="元のゲームデータの読み込みに失敗しました。";enabled=false;}
        }
        void SetAreaLighting(bool house){
            bool transfer=driver&&driver.Transferring&&!driver.ExteriorVisible;
            foreach(var l in garageLights??Array.Empty<Light>())if(l)l.enabled=!house&&!transfer;
            foreach(var l in residenceLights??Array.Empty<Light>())if(l)l.enabled=house;
            if(driver&&nativeLighting!=null){
                int kind=transfer?2:house?1:0;
                if(lightMode!=kind){
                    lightMode=kind;var scene=nativeLighting.scenes[house?0:4];
                    view.backgroundColor=transfer?new Color32(21,30,36,255):new Color(scene.background.x,scene.background.y,scene.background.z);
                    view.farClipPlane=house?1600:180;
                    RenderSettings.fog=!transfer&&scene.hasFog;RenderSettings.fogDensity=scene.fogDensity;RenderSettings.fogColor=new Color(scene.fogColor.x,scene.fogColor.y,scene.fogColor.z);
                    RenderSettings.ambientMode=UnityEngine.Rendering.AmbientMode.Flat;RenderSettings.ambientLight=transfer?new Color(.38f,.4f,.43f):house?new Color(.52f,.56f,.62f):new Color(.25f,.25f,.28f);
                }
            }
        }
        void Notice(string value){message=value;messageTime=3f;}
        Vector3 Local(Vector3 world)=>new Vector3(world.x-origin.x,world.y-origin.y,origin.z-world.z);
        Vector3 World(Vector3 local)=>origin+new Vector3(local.x,local.y,-local.z);
        Vector2 lastMousePosition;bool mouseLook;
        void StopViewSteering(){mouseLook=false;if(driver){driver.ResetViewSteering();driver.LiftInput(0);}}
        void ReleaseViewGesture(){if(driver)driver.ViewSteering.Release();}
        bool SteeringEnabled=>settings&&settings.ViewSteering&&driver&&driver.CanViewSteer;
        void Look(Vector2 delta,bool touch=false){
            if(SteeringEnabled){
                // Normalize iPhone physical pixels to logical landscape design pixels.
                float scale=touch?Mathf.Max(.01f,Screen.width/844f):1;
                settings.SteeringDrag(driver.ViewSteering,delta/scale,driver.SourceYaw,touch,Screen.width/scale);return;
            }
            if(settings)delta=settings.AdjustLook(delta);if(driver&&driver.Mounted)driver.Look(delta.x*.16f);else yaw=Mathf.Repeat(yaw+delta.x*.16f+180f,360f)-180f;pitch=Mathf.Clamp(pitch+delta.y*.13f,-88.9f,88.9f);}
        public bool ResetToSpawn(){
            if(!ready||!driver||!driver.ResetToSpawn()){Notice("駐車・納車が完了してから初期位置へ戻してください");return false;}
            StopViewSteering();pendingDestination=null;state.ResetSpawn();feet=source.Spawn;
            velocity=Vector3.zero;move=stick=Vector2.zero;moveFinger=lookFinger=runFinger=brakeFinger=upFinger=downFinger=-1;
            run=brakeHeld=queuedJump=false;jumpTime=-1;stance=viewMode=0;crouch=prone=0;
            yaw=180;pitch=12.6f;player.position=feet;player.rotation=Quaternion.Euler(0,yaw,0);avatar.Visible=true;
            garageRoot.SetActive(true);if(residenceRoot)residenceRoot.SetActive(false);PoseLift();SetAreaLighting(false);
            if(activities)activities.StopSelected();Notice("初期位置へ戻りました");return true;
        }
        bool StepTo(Vector3 next){
            if(driver&&driver.Outdoor){if(driver.TryWalk(feet,next,out var p0)){feet=p0;return true;}return false;}
            Vector3 p=Local(next);var f=GarageRules.Ground(state,p.x,p.y,p.z);
            bool top=Math.Abs(state.PassengerY-GarageRules.HouseLevel)<.04;
            if(state.AtHouse){
                // Enter the original connected cabin from the actual residence threshold.
                if(top&&GarageRules.DoorReady(state,GarageRules.HouseLevel)&&Mathf.Abs(p.x)<=.49f&&p.z>=53.55f&&p.z<=55.65f){
                    state.AtHouse=false;state.InPassenger=true;state.WalkFloor=GarageRules.HouseLevel;feet=World(new Vector3(p.x,(float)state.PassengerY,p.z));return true;
                }
                if(!ResidencePhysics.Floor(next,out float y)||Mathf.Abs(y-feet.y)>.36f||ResidencePhysics.Blocked(feet,new Vector3(next.x,y,next.z)))return false;
                feet=new Vector3(next.x,y,next.z);return true;
            }
            // Source through-car passenger lift: top door leads straight into house.
            if(state.InPassenger&&top&&p.z>53.65f&&GarageRules.DoorReady(state,GarageRules.HouseLevel)&&Mathf.Abs(p.x)<=.49f&&ResidencePhysics.Floor(next,out float topY)&&Mathf.Abs(topY-feet.y)<=.36f){
                state.InPassenger=false;state.AtHouse=true;feet=new Vector3(next.x,topY,next.z);return true;
            }
            if(f.Kind!=FloorKind.Floor||Math.Abs(f.Height-p.y)>.36)return false;
            feet=World(new Vector3(p.x,(float)f.Height,p.z));
            if(!state.InPassenger&&p.z>=50.34f&&p.z<=53.65f&&Mathf.Abs(p.x)<=.8f&&GarageRules.DoorReady(state,state.WalkFloor))state.InPassenger=true;
            if(state.InPassenger&&!top&&p.z<50.34f&&GarageRules.DoorReady(state,state.PassengerY)){state.InPassenger=false;state.WalkFloor=state.PassengerY;}
            return true;
        }
        void EnsureResidence(){
            if(residenceRoot||residenceLoading)return;
            var scene=SceneManager.GetSceneByName(residenceScene);
            if(scene.IsValid()&&scene.isLoaded){ResidenceLoaded(scene,LoadSceneMode.Additive);return;}
            try{residenceLoading=true;var op=SceneManager.LoadSceneAsync(residenceScene,LoadSceneMode.Additive);if(op==null)throw new InvalidOperationException("Residence scene was not included in build settings");}
            catch(Exception e){residenceLoading=false;pendingDestination=null;Notice("住宅データの読み込みが必要です");Debug.LogException(e);}
        }
        void SceneLoaded(Scene scene,LoadSceneMode mode){
            if(scene.name==residenceScene){ResidenceLoaded(scene,mode);return;}
            foreach(var root in scene.GetRootGameObjects()){
                var deck=root.GetComponent<World159U04StorageAnchor>();if(deck==null)continue;
                deckRoots[deck.level]=deck.sourceRoot;deckLoading.Remove(deck.level);deck.sourceRoot.SetActive(false);
                if(pendingDestination.HasValue&&Math.Abs(pendingDestination.Value-deck.level)<.01){var dest=pendingDestination.Value;pendingDestination=null;SelectFloor(dest);}
                return;
            }
        }
        public bool EnsureParkingDeck(int level){if(level!=-12&&level!=-20&&level!=-28)return false;EnsureDeck(level);return deckRoots.ContainsKey(level);}
        void EnsureDeck(int level){
            if(deckRoots.ContainsKey(level)||deckLoading.Contains(level))return;
            string name=level==-12?"GarageB2":level==-20?"GarageB3":"GarageB4";
            var scene=SceneManager.GetSceneByName(name);if(scene.IsValid()&&scene.isLoaded){SceneLoaded(scene,LoadSceneMode.Additive);return;}
            try{deckLoading.Add(level);var op=SceneManager.LoadSceneAsync(name,LoadSceneMode.Additive);if(op==null)throw new InvalidOperationException("Storage deck scene not included");}
            catch(Exception e){deckLoading.Remove(level);pendingDestination=null;Notice("地下フロアの読み込みが必要です");Debug.LogException(e);}
        }
        void ResidenceLoaded(Scene scene,LoadSceneMode mode){
            if(scene.name!=residenceScene)return;
            var anchor=Array.Find(scene.GetRootGameObjects(),g=>g.GetComponent<World159U04ResidenceAnchor>()!=null);
            if(anchor==null){residenceLoading=false;pendingDestination=null;Debug.LogError("Source residence anchor missing");return;}
            var a=anchor.GetComponent<World159U04ResidenceAnchor>();residenceRoot=a.geometryRoot;physicsRoot=a.physicsRoot;residenceLights=a.lights;
            residenceRoot.SetActive(false);physicsRoot.SetActive(true);SetAreaLighting(false);if(driver)driver.BindResidence(residenceRoot);
            residenceLoading=false;if(pendingDestination.HasValue){double floor=pendingDestination.Value;pendingDestination=null;SelectFloor(floor);}
        }
        void SelectFloor(double level){
            if((level==-12||level==-20)&&state.InPassenger&&!deckRoots.ContainsKey((int)level)){pendingDestination=level;EnsureDeck((int)level);Notice("地下フロアを読み込み中");return;}
            if(level==GarageRules.HouseLevel&&state.InPassenger&&!residenceRoot){pendingDestination=level;EnsureResidence();Notice("住宅を読み込み中");return;}
            if(GarageRules.RequestLift(state,level)){velocity=Vector3.zero;jumpTime=-1;Notice("エレベーター移動中");}else Notice("エレベーター内で階を選択");
        }
        void PoseLift(){
            if(driver&&(driver.Outdoor||driver.Transferring))return;
            Vector3 position=cabin.position;position.y=origin.y+(float)state.PassengerY;cabin.position=position;
            bool top=Math.Abs(state.PassengerY-GarageRules.HouseLevel)<.04;
            foreach(var d in doors??Array.Empty<Door>()){
                float open=d.landing?(Math.Abs(d.level-state.PassengerY)<.04?(float)state.Door:0):((top?d.end==1:d.end==-1)?(float)state.Door:0);
                var p=d.node.position;p.x=origin.x+d.sign*(.31f+.64f*open);d.node.position=p;
            }
            bool house=state.AtHouse||state.InPassenger&&state.PassengerY>3.0;
            // Pre-enable residence during ascent; source garage remains visible for the connected cabin.
            if(residenceRoot&&residenceRoot.activeSelf!=house){residenceRoot.SetActive(house);SetAreaLighting(house);}
            foreach(var d in deckRoots)d.Value.SetActive(!state.AtHouse&&(state.InPassenger?Math.Abs(state.PassengerY-d.Key)<2:state.WalkFloor==d.Key)||parking&&parking.ShowDeck(d.Key));
        }
        void Update(){
            if(!ready)return;
            if(!World159.Performance.World159PerformanceProbe.IsPlayable&&(!settings||settings.Ready))World159.Performance.World159PerformanceProbe.MarkPlayable();
            float dt=Mathf.Min(Time.deltaTime,.1f);
            if(settings&&settings.ModalFreeze){StopViewSteering();move=stick=Vector2.zero;velocity=Vector3.zero;moveFinger=lookFinger=runFinger=brakeFinger=upFinger=downFinger=-1;run=false;queuedJump=false;UpdateFps();return;}
            if((settings&&settings.Open)||(driver&&driver.traffic&&driver.traffic.MapOpen)||(activities&&activities.MenuOpen)||(parking&&(parking.MenuOpen||parking.Following))){modalInput=true;StopViewSteering();if(parking&&(parking.MenuOpen||parking.Following))parking.HandleMenuInput();if(activities&&activities.MenuOpen)activities.HandleMenuInput();move=stick=Vector2.zero;moveFinger=lookFinger=runFinger=brakeFinger=upFinger=downFinger=-1;if(driver)driver.LiftInput(0);run=false;brakeHeld=true;velocity=Vector3.zero;}else{if(modalInput){modalInput=false;brakeHeld=false;brakeFinger=-1;}ReadInput();}if(settings&&settings.ShouldCenterCamera&&lookFinger<0&&!modalInput&&!SteeringEnabled)pitch=Mathf.Lerp(pitch,12.6f,1-Mathf.Exp(-.75f*dt));if(!residenceRoot&&(Local(feet).z>35||driver&&driver.WantsResidence))EnsureResidence();messageTime=Mathf.Max(0,messageTime-dt);
            if(driver){
                driver.Tick(dt,move,brakeHeld||Input.GetKey(KeyCode.Space),feet);
                if(driver.Mounted){
                    bool exterior=driver.ExteriorVisible;bool gallery=driver.Phase==World159U05Driving.DrivePhase.Garage;
                    garageRoot.SetActive(gallery);if(residenceRoot)residenceRoot.SetActive(exterior);SetAreaLighting(exterior);
                    avatar.Visible=false;player.position=carRoot.transform.position;velocity=Vector3.zero;jumpTime=-1;
                    UpdateFps();return;
                }
                if(driver.Outdoor){garageRoot.SetActive(false);if(residenceRoot)residenceRoot.SetActive(true);SetAreaLighting(true);}
            }
            if(state.InPassenger&&state.Phase!=LiftPhase.Idle){
                GarageRules.TickLift(state,dt);var p=Local(feet);p.y=(float)state.PassengerY;feet=World(p);velocity=Vector3.zero;PoseLift();
            }else{
                crouch=Mathf.Lerp(crouch,stance==1?1:0,1-Mathf.Exp(-12*dt));prone=Mathf.Lerp(prone,stance==2?1:0,1-Mathf.Exp(-8*dt));
                if(queuedJump&&jumpTime<0&&stance!=2){stance=0;crouch=0;jumpTime=0;}
                queuedJump=false;if(jumpTime>=0){jumpTime+=dt;if(jumpTime>=GarageRules.JumpDuration)jumpTime=-1;}
                double speed=GarageRules.Speed(move.magnitude,run,stance==0,crouch,prone);
                Vector3 input=new Vector3(move.x,0,move.y);if(input.sqrMagnitude>1)input.Normalize();
                Vector3 target=input.sqrMagnitude>0?Quaternion.Euler(0,yaw,0)*input.normalized*(float)speed:Vector3.zero;
                velocity=Vector3.Lerp(velocity,target,(float)GarageRules.Smooth(dt,move.magnitude>.10f));
                Vector3 displacement=velocity*dt;int n=Mathf.Max(1,Mathf.CeilToInt(displacement.magnitude/.075f));Vector3 d=displacement/n;
                Vector3 before=feet;
                for(int i=0;i<n;i++){if(StepTo(feet+d))continue;if(!StepTo(feet+Vector3.right*d.x)&&!StepTo(feet+Vector3.forward*d.z)){velocity=Vector3.zero;break;}}
                float actual=Vector3.Distance(feet,before)/Mathf.Max(dt,.001f);
                if(actual>.04f&&velocity.sqrMagnitude>.001f){var rot=Quaternion.LookRotation(velocity.normalized,Vector3.up);player.rotation=Quaternion.Slerp(player.rotation,rot,1-Mathf.Exp(-26*dt));}
                string motion=jumpTime>=0?"jump":actual>.05f?(run&&stance==0&&actual>1.9?"run":"walk"):"idle";
                avatar.Step(motion,dt,actual,stance!=0,Mathf.Max(0,jumpTime));
                PoseLift();
            }
            float jump=jumpTime>=0?(float)GarageRules.JumpHeight(jumpTime):0;
            player.position=feet+Vector3.up*jump;avatar.Visible=viewMode!=1;
            UpdateFps();
        }
        void UpdateFps(){frameCount++;fpsTime+=Time.unscaledDeltaTime;if(fpsTime>.5f){fps=frameCount/fpsTime;fpsTime=0;frameCount=0;}}
        void LateUpdate(){
            if(!ready)return;if(parking&&parking.CameraPose(view))return;if(driver&&driver.Mounted){driver.CameraPose(view,pitch,viewMode);return;}float jump=jumpTime>=0?(float)GarageRules.JumpHeight(jumpTime):0;
            Quaternion rot=Quaternion.Euler(pitch,yaw+(viewMode==2?180:0),0);
            if(viewMode==1){view.transform.SetPositionAndRotation(feet+Vector3.up*(Mathf.Max(.32f,1.57f-.45f*crouch-1.12f*prone)+jump),rot);return;}
            Vector3 focus=feet+Vector3.up*(1.73f-.42f*crouch-1.02f*prone+jump*.65f)-Quaternion.Euler(0,yaw,0)*Vector3.right*.52f;
            Vector3 desired=focus-rot*Vector3.forward*3.15f;
            if(state.AtHouse)desired=ResidencePhysics.CameraClear(focus,desired);
            view.transform.position=desired;view.transform.rotation=Quaternion.LookRotation(focus-desired,Vector3.up);
        }
        Rect Safe()=>Screen.safeArea;
        Vector2 GuiPoint(Vector2 position)=>new Vector2(position.x,Screen.height-position.y);
        Rect ButtonRect(int i){if(settings&&settings.Ready)return settings.ControlRect(i,driver&&driver.Mounted);Rect s=Safe();float k=Mathf.Max(.65f,Mathf.Min(s.width/844f,s.height/390f));float x=s.xMax-68*k,y=Screen.height-s.yMin-70*k;return new Rect(x-(i%2)*76*k,y-(i/2)*58*k,68*k,50*k);}
        Rect FloorRect(int i){Rect s=Safe();float k=Mathf.Max(.7f,Mathf.Min(s.width/844f,s.height/390f));return new Rect(s.xMax-60*k-i*58*k,Screen.height-s.yMax+12*k,52*k,42*k);}
        void ToggleRide(){
            if(!driver||parking&&!parking.CanRide)return;
            if(driver.Toggle(feet,state,out var exit)){
                if(!driver.Mounted){feet=exit;player.position=feet;velocity=Vector3.zero;avatar.Visible=true;}
                move=stick=Vector2.zero;moveFinger=lookFinger=brakeFinger=-1;brakeHeld=false;
            }
            Notice(driver.Status);
        }
        Rect RideRect(){if(settings&&settings.Ready)return settings.RideRect(driver&&driver.Mounted);Rect s=Safe();float k=Mathf.Max(.65f,Mathf.Min(s.width/844f,s.height/390f));return new Rect(s.xMax-162*k,Screen.height-s.yMin-254*k,150*k,42*k);}
        Rect AltRect(int sign){Rect s=Safe();float k=Mathf.Max(.65f,Mathf.Min(s.width/844f,s.height/390f));return new Rect(s.x+154*k,Screen.height-s.yMin-(sign>0?168:110)*k,72*k,48*k);}
        bool ButtonDown(Vector2 p,int finger){
            if(parking&&parking.Consume(p))return true;
            if(activities&&activities.Consume(p))return true;
            if(marine&&marine.Consume(p))return true;
            if(driver&&RideRect().Contains(p)){ToggleRide();return true;}
            if(driver&&driver.Mounted){
                if(driver.MorphAvailable&&driver.Outdoor&&driver.morph.VerticalControl){if(AltRect(1).Contains(p)){upFinger=finger;return true;}if(AltRect(-1).Contains(p)){downFinger=finger;return true;}}
                for(int i=0;i<5;i++)if(ButtonRect(i).Contains(p)){
                    if(i==0){brakeHeld=true;brakeFinger=finger;}else if(i==1){if(driver.Outdoor){if(driver.MorphAvailable)driver.ToggleFlight();}else driver.Depart();Notice(driver.Status);}
                    else if(i==2&&driver.Outdoor&&driver.MorphAvailable){driver.ToggleSea();Notice(driver.Status);}
                    else if(i==3)viewMode=(viewMode+1)%3;
                    else if(i==4&&driver.Outdoor&&driver.MorphAvailable&&(driver.morph.Mode==World159.U07.NexusMode.Sea||driver.morph.Mode==World159.U07.NexusMode.Dive)){driver.ToggleDive();Notice(driver.Status);}
                    return true;
                }
                return false;
            }
            for(int i=0;i<5;i++)if(ButtonRect(i).Contains(p)){
                if(i==0)queuedJump=true;else if(i==1)stance=stance==1?0:1;else if(i==2)stance=stance==2?0:2;else if(i==3)viewMode=(viewMode+1)%3;else{run=true;runFinger=finger;}return true;
            }
            if(state.InPassenger)for(int i=0;i<4;i++)if(FloorRect(i).Contains(p)){SelectFloor(new[]{GarageRules.HouseLevel,0,-12,-20}[i]);return true;}
            return false;
        }
        void ReadInput(){
            move=new Vector2((Input.GetKey(KeyCode.D)?1:0)-(Input.GetKey(KeyCode.A)?1:0),(Input.GetKey(KeyCode.W)?1:0)-(Input.GetKey(KeyCode.S)?1:0));
            if(driver&&Input.GetKeyDown(KeyCode.P))ToggleRide();if(driver&&Input.GetKeyDown(KeyCode.E)&&driver.Mounted&&!driver.Outdoor){driver.Depart();Notice(driver.Status);}
            if(driver&&driver.Mounted&&driver.Outdoor&&driver.MorphAvailable){if(Input.GetKeyDown(KeyCode.F)){driver.ToggleFlight();Notice(driver.Status);}if(Input.GetKeyDown(KeyCode.B)){driver.ToggleSea();Notice(driver.Status);}if(Input.GetKeyDown(KeyCode.G)){driver.ToggleDive();Notice(driver.Status);}}if(Input.GetKeyDown(KeyCode.Space)&&(!driver||!driver.Mounted))queuedJump=true;if(Input.GetKeyDown(KeyCode.C))stance=stance==1?0:1;if(Input.GetKeyDown(KeyCode.Z))stance=stance==2?0:2;if(Input.GetKeyDown(KeyCode.V))viewMode=(viewMode+1)%3;
            if(state.InPassenger){if(Input.GetKeyDown(KeyCode.Alpha1))SelectFloor(GarageRules.HouseLevel);if(Input.GetKeyDown(KeyCode.Alpha2))SelectFloor(0);if(Input.GetKeyDown(KeyCode.Alpha3))SelectFloor(-12);if(Input.GetKeyDown(KeyCode.Alpha4))SelectFloor(-20);}
            if(driver)driver.SyncViewSteering(settings&&settings.ViewSteering);
            if(Input.touchCount>0){
                if(mouseLook){mouseLook=false;ReleaseViewGesture();}
                for(int i=0;i<Input.touchCount;i++){
                    Touch t=Input.GetTouch(i);Vector2 p=GuiPoint(t.position);
                    if(t.phase==TouchPhase.Began){if(settings&&settings.TryOpen(p))continue;if(driver&&driver.traffic&&driver.traffic.ConsumeMapTouch(p))continue;if(ButtonDown(p,t.fingerId))continue;if((settings&&settings.Ready?settings.MoveTouch(p):p.x<Screen.width*.36f&&p.y>Screen.height*.40f)&&moveFinger<0){moveFinger=t.fingerId;stickStart=p;stick=Vector2.zero;}else if(lookFinger<0&&p.x>=Screen.width*.36f){lookFinger=t.fingerId;ReleaseViewGesture();}}
                    if(t.phase==TouchPhase.Moved){if(t.fingerId==moveFinger)stick=Vector2.ClampMagnitude((p-stickStart)/(settings&&settings.Ready?Mathf.Max(20,settings.MoveRect().width*.58f):65f),1);else if(t.fingerId==lookFinger)Look(t.deltaPosition,true);}
                    if(t.phase==TouchPhase.Ended||t.phase==TouchPhase.Canceled){if(t.fingerId==moveFinger){moveFinger=-1;stick=Vector2.zero;}if(t.fingerId==lookFinger){lookFinger=-1;ReleaseViewGesture();}if(t.fingerId==runFinger){runFinger=-1;run=false;}if(t.fingerId==brakeFinger){brakeFinger=-1;brakeHeld=false;}if(t.fingerId==upFinger)upFinger=-1;if(t.fingerId==downFinger)downFinger=-1;}
                }
                if(moveFinger>=0)move=new Vector2(stick.x,-stick.y);
            }else{
                if(lookFinger>=0)ReleaseViewGesture();moveFinger=lookFinger=runFinger=-1;stick=Vector2.zero;run=Input.GetKey(KeyCode.LeftShift)||Input.GetKey(KeyCode.RightShift);
                if(Input.GetMouseButtonDown(0)){var p=GuiPoint(Input.mousePosition);if(settings&&settings.TryOpen(p)){}else if(!driver||!driver.traffic||!driver.traffic.ConsumeMapTouch(p))ButtonDown(p,-2);}if(Input.GetMouseButtonUp(0)){brakeHeld=false;brakeFinger=upFinger=downFinger=-1;}
                if(Input.GetMouseButton(1)){
                    Vector2 pos=Input.mousePosition;
                    if(SteeringEnabled){if(mouseLook)Look(pos-lastMousePosition);else ReleaseViewGesture();}
                    else Look(new Vector2(Input.GetAxis("Mouse X"),Input.GetAxis("Mouse Y"))*10f);
                    lastMousePosition=pos;mouseLook=true;
                }else if(mouseLook){mouseLook=false;ReleaseViewGesture();}
            }
            if(driver){
                bool up=Input.GetKey(KeyCode.E)||upFinger!=-1,down=Input.GetKey(KeyCode.Q)||downFinger!=-1;
                double explicitLift=(up?1:0)-(down?1:0);
                driver.LiftInput((float)(SteeringEnabled?driver.ViewSteering.ResolveLift(explicitLift,up||down):explicitLift));
            }
            move=Vector2.ClampMagnitude(move,1);
        }
        void OnGUI(){
            if(!ready||parking&&parking.MenuOpen||settings&&settings.SuppressGameHud||Event.current.type!=EventType.Repaint)return;
            if(label==null){label=new GUIStyle(GUI.skin.label){fontSize=18,normal={textColor=Color.white}};button=new GUIStyle(GUI.skin.box){fontSize=15,alignment=TextAnchor.MiddleCenter,normal={textColor=Color.white}};pixel=new Texture2D(1,1);pixel.SetPixel(0,0,Color.white);pixel.Apply();}
            GUI.color=new Color(.08f,.15f,.2f,.85f);GUI.DrawTexture(new Rect(Safe().x+12,Screen.height-Safe().yMax+12,228,40),pixel);GUI.color=Color.white;
            GUI.Label(new Rect(Safe().x+20,Screen.height-Safe().yMax+20,220,32),(driver&&driver.Outdoor?(driver.MorphAvailable?driver.morph.ModeLabel:"市街地"):driver&&driver.Transferring?"車両移動":state.AtHouse?"住宅":state.InPassenger?"エレベーター":state.WalkFloor==0?"B1 ガレージ":state.WalkFloor==-12?"B2":"B3")+"  FPS "+fps.ToString("0"),label);
            bool transforms=driver&&driver.Outdoor&&driver.MorphAvailable;
            string[] buttons=driver&&driver.Mounted?new[]{"ブレーキ",driver.Phase==World159U05Driving.DrivePhase.Garage?"出庫":transforms?(driver.morph.Mode==World159.U07.NexusMode.Air?"着陸":"飛行"):"",transforms?"海上/陸上":"", "視点",transforms&&(driver.morph.Mode==World159.U07.NexusMode.Sea||driver.morph.Mode==World159.U07.NexusMode.Dive)?(driver.morph.Mode==World159.U07.NexusMode.Dive?"浮上":"潜航"):""}:new[]{"ジャンプ","しゃがむ","伏せる","視点","走る"};for(int i=0;i<buttons.Length;i++){if(string.IsNullOrEmpty(buttons[i]))continue;GUI.color=new Color(.08f,.15f,.2f,.82f*(settings?settings.ControlOpacity(i,driver&&driver.Mounted):1));GUI.DrawTexture(ButtonRect(i),pixel);GUI.color=Color.white;if(settings)GUI.color=new Color(1,1,1,settings.ControlOpacity(i,driver&&driver.Mounted));GUI.Box(ButtonRect(i),buttons[i],button);GUI.color=Color.white;}
            if(transforms&&driver.Mounted&&driver.morph.VerticalControl){for(int i=0;i<2;i++){var rect=AltRect(i==0?1:-1);GUI.color=new Color(.08f,.15f,.2f,.85f);GUI.DrawTexture(rect,pixel);GUI.color=Color.white;GUI.Box(rect,i==0?"上昇":"降下",button);}}
            if(driver){
                float rideAlpha=settings?settings.RideOpacity:1;GUI.color=new Color(.08f,.15f,.2f,.85f*rideAlpha);GUI.DrawTexture(RideRect(),pixel);GUI.color=new Color(1,1,1,rideAlpha);GUI.Box(RideRect(),driver.Mounted?"下車":"乗車",button);GUI.color=Color.white;
                if(driver.Mounted)GUI.Label(new Rect(Safe().x+15,60,360,32),Mathf.RoundToInt((float)Math.Abs(driver.Speed)*3.6f)+" km/h  "+(transforms&&!driver.LandDriving?driver.morph.Mode==World159.U07.NexusMode.Dive?"深度 "+driver.morph.Depth.ToString("0.0")+"m ":"高度 "+Mathf.Max(0,carRoot.transform.position.y-.05f).ToString("0.0")+"m ":"")+driver.Status,label);
            }
            if(state.InPassenger&&(!driver||!driver.Mounted))for(int i=0;i<4;i++){GUI.color=new Color(.08f,.15f,.2f,.85f);GUI.DrawTexture(FloorRect(i),pixel);GUI.color=Color.white;GUI.Box(FloorRect(i),new[]{"1F","B1","B2","B3"}[i],button);}
            if(messageTime>0)GUI.Label(new Rect(Screen.width*.5f-160,56,320,33),message,label);
            var moveRect=settings&&settings.Ready?settings.MoveRect():new Rect(Safe().x+26,Screen.height-Safe().yMin-139,112,112);var center=moveFinger>=0?stickStart:moveRect.center;float stickHalf=moveRect.width*.5f,stickAlpha=settings?settings.MoveOpacity:1;GUI.color=new Color(.1f,.18f,.23f,.48f*stickAlpha);GUI.DrawTexture(new Rect(center.x-stickHalf,center.y-stickHalf,stickHalf*2,stickHalf*2),pixel);GUI.color=new Color(.8f,.92f,.95f,.78f*stickAlpha);Vector2 knob=center+stick*stickHalf;float knobHalf=stickHalf*.32f;GUI.DrawTexture(new Rect(knob.x-knobHalf,knob.y-knobHalf,knobHalf*2,knobHalf*2),pixel);GUI.color=Color.white;
            GUI.DrawTexture(new Rect(Screen.width*.5f-2,Screen.height*.5f-2,4,4),pixel);
        }
        void OnApplicationPause(bool paused){if(paused)StopViewSteering();}
        void OnApplicationFocus(bool focused){if(!focused){StopViewSteering();moveFinger=lookFinger=runFinger=upFinger=downFinger=-1;if(driver)driver.LiftInput(0);move=stick=Vector2.zero;run=false;brakeHeld=false;brakeFinger=-1;velocity=Vector3.zero;}}
        void OnDestroy(){SceneManager.sceneLoaded-=SceneLoaded;avatar?.Dispose();if(pixel)Destroy(pixel);}
    }
}
