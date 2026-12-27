using System;
using System.Collections;
using System.IO;
using UnityEngine;
using UnityEngine.Rendering;

namespace World159 {
    // Standalone Unity native scene. The web/Godot projects are unchanged.
    public sealed class World159Pilot : MonoBehaviour {
        const float Radius=.20f, StandHeight=1.65f, CrouchHeight=1.02f, WalkSpeed=3f, RunSpeed=5f, Gravity=19f;
        static readonly Vector3[] Spawns={new Vector3(6.4f,.16f,2.4f),new Vector3(17.35f,4.12f,7.3f)};
        CharacterController player;Camera view;World159Avatar avatar;GameObject house;World159HouseLod lod;
        string gender="male";float yaw,pitch=2.8f,vertical,airTime,fpsTimer,frameTime;int frameCount,floor;
        bool crouched,firstPerson,sprint,queuedJump,loaded,qa;Vector2 move,qaMove,stickStart,stickDelta,lastMouse;int stickId=-1,lookId=-1,sprintId=-1;string fpsText="--",lodText="";
        GUIStyle labelStyle,buttonStyle,activeStyle;Texture2D pixel;Rect safe;float uiScale=1,uiWidth=1280,uiHeight=720;Vector2 uiOffset;
        [SerializeField] bool runQaOnPlay=false;
        double bootStart;
        float readyMs;
        void Start(){
            bootStart=Time.realtimeSinceStartupAsDouble;
            Application.targetFrameRate=60;QualitySettings.vSyncCount=0;QualitySettings.shadows=ShadowQuality.Disable;QualitySettings.antiAliasing=0;Screen.sleepTimeout=SleepTimeout.NeverSleep;
            Screen.orientation=ScreenOrientation.LandscapeLeft;Physics.queriesHitBackfaces=true;
            house=Resources.Load<GameObject>("World159/house");if(house==null){Debug.LogError("Import Assets/Resources/World159/house.w159house first.");enabled=false;return;}house=Instantiate(house);house.name="U02 Imported Residence";
            var p=new GameObject("Player controller");p.layer=2;player=p.AddComponent<CharacterController>();player.radius=Radius;player.height=StandHeight;player.center=Vector3.up*(StandHeight*.5f);player.skinWidth=.025f;player.stepOffset=.28f;player.slopeLimit=52;player.minMoveDistance=0;
            var cam=new GameObject("Native camera");view=cam.AddComponent<Camera>();view.tag="MainCamera";view.fieldOfView=69;view.nearClipPlane=.07f;view.farClipPlane=160f;view.clearFlags=CameraClearFlags.SolidColor;view.backgroundColor=new Color(.61f,.73f,.82f);view.allowHDR=false;view.allowMSAA=false;
            avatar=new World159Avatar(gender,player.transform);LoadFloor(0);Physics.SyncTransforms();lod=house.GetComponent<World159HouseLod>();if(lod!=null)lod.Initialize(view);loaded=true;readyMs=(float)((Time.realtimeSinceStartupAsDouble-bootStart)*1000);qa=runQaOnPlay||Array.IndexOf(Environment.GetCommandLineArgs(),"--world159-qa")>=0;
            Debug.Log($"U02_NATIVE_READY scene_start_ms={readyMs:F1} (excludes engine launch; not measured on this environment)");if(qa)StartCoroutine(RunQa());
        }
        void LoadFloor(int i){floor=Mathf.Clamp(i,0,1);player.enabled=false;player.transform.position=Spawns[floor];player.enabled=true;vertical=0;airTime=0;yaw=floor==0?0:90;pitch=2.8f;player.transform.rotation=Quaternion.Euler(0,yaw,0);Physics.SyncTransforms();}
        void Look(Vector2 delta){yaw=Mathf.Repeat(yaw+delta.x*.16f+180,360)-180;pitch=Mathf.Clamp(pitch-delta.y*.13f,-60,65);} // screen-space Y up = look down (inverted)
        void SetCrouch(bool value){
            if(value==crouched)return;
            if(!value){Vector3 b=player.transform.position+Vector3.up*(Radius+.04f),t=player.transform.position+Vector3.up*(StandHeight-Radius);if(Physics.CheckCapsule(b,t,Radius*.94f,~(1<<2),QueryTriggerInteraction.Ignore))return;}
            crouched=value;float h=crouched?CrouchHeight:StandHeight;player.height=h;player.center=Vector3.up*(h*.5f);player.stepOffset=crouched ? .18f : .28f;
        }
        void SwitchAvatar(){var next=gender=="male"?"female":"male";try{var replacement=new World159Avatar(next,player.transform);avatar.Dispose();avatar=replacement;gender=next;avatar.Visible=!firstPerson;}catch(Exception e){Debug.LogError("Avatar switch failed: "+e.Message);}}
        void Update(){if(!loaded)return;float dt=Mathf.Min(Time.deltaTime,.10f);UpdateLayout();if(qa)move=qaMove;else ReadInput();
            float speed=crouched?1.4f:(sprint||Input.GetKey(KeyCode.LeftShift)?RunSpeed:WalkSpeed);var direction=Quaternion.Euler(0,yaw,0)*new Vector3(move.x,0,move.y);if(direction.sqrMagnitude>1)direction.Normalize();
            if(direction.sqrMagnitude>.001f){Quaternion target=Quaternion.LookRotation(direction,Vector3.up);player.transform.rotation=Quaternion.RotateTowards(player.transform.rotation,target,720*dt);}
            // Substep large frame intervals to avoid clipping; controller uses real native collision.
            Vector3 begin=player.transform.position;int steps=Mathf.Max(1,Mathf.CeilToInt(dt/(1f/60f)));float h=dt/steps;
            for(int k=0;k<steps;k++){
                if(player.isGrounded&&vertical<0)vertical=-2f;
                if(queuedJump&&player.isGrounded&&!crouched){vertical=5.0f;airTime=0;}queuedJump=false;
                vertical-=Gravity*h;CollisionFlags flags=player.Move((direction*speed+Vector3.up*vertical)*h);
                if((flags&CollisionFlags.Above)!=0&&vertical>0)vertical=0;if((flags&CollisionFlags.Below)!=0&&vertical<0)vertical=-2f;
            }
            if(player.transform.position.y < -12)LoadFloor(floor);
            bool grounded=player.isGrounded;airTime=grounded?0:airTime+dt;Vector3 delta=player.transform.position-begin;float actual=new Vector2(delta.x,delta.z).magnitude/Mathf.Max(dt,.001f);string state=!grounded&&airTime>.04f?"jump":actual>.10f?(speed>4&&!crouched?"run":"walk"):"idle";
            avatar.Visible=!firstPerson;avatar.Step(state,dt,actual,crouched,airTime);
            fpsTimer+=Time.unscaledDeltaTime;frameTime+=Time.unscaledDeltaTime;frameCount++;if(fpsTimer>=.5f){fpsText=(frameCount/Mathf.Max(frameTime,.001f)).ToString("0.0");fpsTimer=0;frameCount=0;frameTime=0;if(lod!=null)lodText=$"LOD {lod.FarCount}/40 | Mesh {lod.ActiveTriangles/1000}k";}
        }
        void LateUpdate(){if(!loaded)return;float h=crouched?1.06f:1.64f;Vector3 pivot=player.transform.position+Vector3.up*h;Quaternion rot=Quaternion.Euler(pitch,yaw,0);Vector3 desired=pivot-rot*Vector3.forward*3.0f;view.transform.rotation=rot;
            if(firstPerson)view.transform.position=pivot;
            else{Vector3 diff=desired-pivot;if(Physics.SphereCast(pivot,.13f,diff.normalized,out RaycastHit hit,diff.magnitude,~(1<<2),QueryTriggerInteraction.Ignore))desired=pivot+diff.normalized*Mathf.Max(.05f,hit.distance-.08f);view.transform.position=desired;}
            if(lod!=null)lod.Refresh();
        }
        void UpdateLayout(){safe=Screen.safeArea;uiScale=Mathf.Max(.1f,Mathf.Min(safe.width/1280f,safe.height/720f));uiWidth=safe.width/uiScale;uiHeight=safe.height/uiScale;uiOffset=new Vector2(safe.x,Screen.height-safe.yMax);}
        Vector2 UI(Vector2 screen){return (new Vector2(screen.x,Screen.height-screen.y)-uiOffset)/uiScale;}
        Rect Btn(string id){switch(id){case "RUN":return new Rect(uiWidth-222,uiHeight-174,94,66);case "JUMP":return new Rect(uiWidth-116,uiHeight-174,94,66);case "CROUCH":return new Rect(uiWidth-222,uiHeight-96,94,66);case "VIEW":return new Rect(uiWidth-116,uiHeight-96,94,66);case "1F":return new Rect(uiWidth*.5f-74,14,64,44);case "2F":return new Rect(uiWidth*.5f+8,14,64,44);case "LOD":return new Rect(uiWidth-290,14,118,44);default:return new Rect(uiWidth-160,14,138,44);}}
        static readonly string[] Buttons={"RUN","JUMP","CROUCH","VIEW","1F","2F","LOD","AVATAR"};
        bool HitButton(Vector2 pos,int finger){foreach(var id in Buttons)if(Btn(id).Contains(pos)){switch(id){case "RUN":if(finger>=0){sprint=true;sprintId=finger;}else sprint=!sprint;break;case "JUMP":queuedJump=true;break;case "CROUCH":SetCrouch(!crouched);break;case "VIEW":firstPerson=!firstPerson;break;case "1F":LoadFloor(0);break;case "2F":LoadFloor(1);break;case "LOD":if(lod!=null){lod.enabledLod=!lod.enabledLod;lod.Refresh(true);}break;case "AVATAR":SwitchAvatar();break;}return true;}return false;}
        void ReadInput(){
            move=new Vector2((Input.GetKey(KeyCode.D)?1:0)-(Input.GetKey(KeyCode.A)?1:0),(Input.GetKey(KeyCode.W)?1:0)-(Input.GetKey(KeyCode.S)?1:0));
            if(Input.GetKeyDown(KeyCode.Space))queuedJump=true;if(Input.GetKeyDown(KeyCode.C))SetCrouch(!crouched);if(Input.GetKeyDown(KeyCode.V))firstPerson=!firstPerson;if(Input.GetKeyDown(KeyCode.Alpha1))LoadFloor(0);if(Input.GetKeyDown(KeyCode.Alpha2))LoadFloor(1);if(Input.GetKeyDown(KeyCode.G))SwitchAvatar();if(Input.GetKeyDown(KeyCode.L)&&lod!=null){lod.enabledLod=!lod.enabledLod;lod.Refresh(true);}
            if(Input.touchCount>0){
                for(int i=0;i<Input.touchCount;i++){
                    Touch t=Input.GetTouch(i);Vector2 p=UI(t.position);
                    if(t.phase==TouchPhase.Began){if(HitButton(p,t.fingerId))continue;if(p.x<uiWidth*.36f&&p.y>uiHeight*.45f&&stickId<0){stickId=t.fingerId;stickStart=p;stickDelta=Vector2.zero;}else if(p.x>=uiWidth*.36f&&lookId<0)lookId=t.fingerId;}
                    else if(t.phase==TouchPhase.Moved){if(t.fingerId==stickId)stickDelta=Vector2.ClampMagnitude((p-stickStart)/65f,1);else if(t.fingerId==lookId)Look(new Vector2(t.deltaPosition.x,-t.deltaPosition.y)/uiScale);}
                    if(t.phase==TouchPhase.Ended||t.phase==TouchPhase.Canceled){if(t.fingerId==stickId){stickId=-1;stickDelta=Vector2.zero;}if(t.fingerId==lookId)lookId=-1;if(t.fingerId==sprintId){sprintId=-1;sprint=false;}}
                }
                if(stickId>=0)move=new Vector2(stickDelta.x,-stickDelta.y);
            }else{stickId=-1;lookId=-1;stickDelta=Vector2.zero;if(sprintId>=0){sprintId=-1;sprint=false;}Vector2 ms=UI(Input.mousePosition);if(Input.GetMouseButtonDown(0))HitButton(ms,-1);if(Input.GetMouseButton(1)&&!Input.GetMouseButtonDown(1))Look(ms-lastMouse);lastMouse=ms;}
            move=Vector2.ClampMagnitude(move,1);
        }
        void InitGui(){if(labelStyle!=null)return;pixel=new Texture2D(1,1);pixel.SetPixel(0,0,Color.white);pixel.Apply();labelStyle=new GUIStyle(GUI.skin.label){fontSize=20,normal={textColor=Color.white}};buttonStyle=new GUIStyle(GUI.skin.box){fontSize=18,alignment=TextAnchor.MiddleCenter,normal={textColor=Color.white}};activeStyle=buttonStyle;}
        void OnGUI(){if(!loaded)return;InitGui();Matrix4x4 previous=GUI.matrix;GUI.matrix=Matrix4x4.TRS(new Vector3(uiOffset.x,uiOffset.y,0),Quaternion.identity,new Vector3(uiScale,uiScale,1));Color old=GUI.color;GUI.color=new Color(.05f,.10f,.14f,.8f);GUI.DrawTexture(new Rect(18,14,370,44),pixel);GUI.color=Color.white;GUI.Label(new Rect(27,22,352,35),"WORLD159  UNITY U02  |  FPS "+fpsText,labelStyle);
            foreach(var b in Buttons){Rect rect=Btn(b);bool active=b=="RUN"&&sprint||b=="CROUCH"&&crouched||b=="VIEW"&&firstPerson||b=="1F"&&floor==0||b=="2F"&&floor==1||b=="LOD"&&lod!=null&&lod.enabledLod;GUI.color=active?new Color(.22f,.48f,.60f,.95f):new Color(.05f,.10f,.14f,.78f);GUI.DrawTexture(rect,pixel);GUI.color=Color.white;GUI.Box(rect,b=="AVATAR"?(gender=="male"?"DREYAR":"EVE"):(b=="LOD"?(lod!=null&&lod.enabledLod?"LOD ON":"LOD OFF"):b),active?activeStyle:buttonStyle);}
            if(lod!=null){GUI.color=new Color(.05f,.10f,.14f,.8f);GUI.DrawTexture(new Rect(18,62,370,34),pixel);GUI.color=Color.white;GUI.Label(new Rect(27,65,354,31),lodText,labelStyle);}
            Vector2 origin=stickId>=0?stickStart:new Vector2(110,uiHeight-115);GUI.color=new Color(.10f,.18f,.23f,.45f);GUI.DrawTexture(new Rect(origin.x-62,origin.y-62,124,124),pixel);Vector2 knob=origin+stickDelta*65;GUI.color=new Color(.76f,.9f,.96f,.8f);GUI.DrawTexture(new Rect(knob.x-20,knob.y-20,40,40),pixel);GUI.color=Color.white;GUI.DrawTexture(new Rect(uiWidth*.5f-2,uiHeight*.5f-2,4,4),pixel);GUI.color=old;GUI.matrix=previous;}
        [Serializable] class WalkResult{public int floor;public float moved,positionY;public bool grounded,pass;}
        [Serializable] class FrameResult{public int floor,frames;public float averageFps,medianMs,p95Ms;public int activeTriangles,farVariants;}
        [Serializable] class QaResult{public FrameResult[] frameSamples;public WalkResult[] walks;public bool jump,crouch,look,wall,avatarSwitch;public string renderer;public bool realMobileDevice;public float sceneStartMs;public int nearTriangles,activeTriangles,farVariants;public bool lodToggle;}
        IEnumerator RunQa(){var results=new WalkResult[2];var samples=SystemInfo.graphicsDeviceType==GraphicsDeviceType.Null?new FrameResult[0]:new FrameResult[2];float[] floors={0,4};for(int i=0;i<2;i++){LoadFloor(i);qaMove=Vector2.zero;yield return new WaitForSeconds(.6f);Vector3 start=player.transform.position;qaMove=Vector2.up;yield return new WaitForSeconds(.64f);qaMove=Vector2.zero;yield return new WaitForSeconds(.25f);Vector3 p=player.transform.position;float dist=new Vector2(p.x-start.x,p.z-start.z).magnitude;results[i]=new WalkResult{floor=i+1,moved=dist,positionY=p.y,grounded=player.isGrounded,pass=dist>.6f&&player.isGrounded&&Mathf.Abs(p.y-floors[i])<.25f&&Mathf.Abs(start.y-floors[i])<.25f};if(SystemInfo.graphicsDeviceType!=GraphicsDeviceType.Null){ScreenCapture.CaptureScreenshot(Path.Combine(Application.persistentDataPath,"unity_u02_floor_"+(i+1)+".png"));yield return new WaitForSeconds(.5f);
                    var times=new float[90];float sum=0;for(int j=0;j<times.Length;j++){yield return null;times[j]=Time.unscaledDeltaTime*1000;sum+=times[j];}Array.Sort(times);
                    samples[i]=new FrameResult{floor=i+1,frames=times.Length,averageFps=1000*times.Length/Mathf.Max(sum,.001f),medianMs=times[times.Length/2],p95Ms=times[Mathf.CeilToInt(times.Length*.95f)-1],activeTriangles=lod!=null?lod.ActiveTriangles:0,farVariants=lod!=null?lod.FarCount:0};
                }}
            LoadFloor(0);yield return new WaitForSeconds(.5f);float gy=player.transform.position.y,max=gy;queuedJump=true;for(int i=0;i<45;i++){yield return null;max=Mathf.Max(max,player.transform.position.y);}yield return new WaitForSeconds(.7f);bool jump=max-gy>.25f;
            SetCrouch(true);bool down=crouched&&player.height<1.1f;SetCrouch(false);bool up=!crouched;float y0=yaw,p0=pitch;Look(new Vector2(30,-20));bool look=yaw>y0&&pitch>p0;
            bool wall=false;Vector3 pos=player.transform.position;foreach(Vector3 dir in new[]{Vector3.right,Vector3.left,Vector3.forward,Vector3.back}){if(Physics.Raycast(pos+Vector3.up*.9f,dir,out RaycastHit hit,10,~(1<<2),QueryTriggerInteraction.Ignore)){var flags=player.Move(dir*(hit.distance+.3f));wall=(flags&CollisionFlags.Sides)!=0;break;}}LoadFloor(0);
            var wasGender=gender;SwitchAvatar();bool switched=gender!=wasGender;SwitchAvatar();bool lodOk=false;if(lod!=null){lod.enabledLod=false;lod.Refresh(true);lodOk=lod.ActiveTriangles==lod.NearTriangles&&lod.FarCount==0;lod.enabledLod=true;Vector3 savedCamera=view.transform.position;view.transform.position=new Vector3(300,300,300);lod.Refresh(true);lodOk=lodOk&&lod.ActiveTriangles==858775&&lod.FarCount==40;view.transform.position=savedCamera;lod.Refresh(true);}var report=new QaResult{frameSamples=samples,sceneStartMs=readyMs,nearTriangles=lod!=null?lod.NearTriangles:0,activeTriangles=lod!=null?lod.ActiveTriangles:0,farVariants=lod!=null?lod.FarCount:0,lodToggle=lodOk,walks=results,jump=jump,crouch=down&&up,look=look,wall=wall,avatarSwitch=switched,renderer=SystemInfo.graphicsDeviceName,realMobileDevice=Application.isMobilePlatform};string json=JsonUtility.ToJson(report,true);File.WriteAllText(Path.Combine(Application.persistentDataPath,"unity_u02_qa.json"),json);Debug.Log("U02_QA "+json);bool pass=results[0].pass&&results[1].pass&&report.jump&&report.crouch&&report.look&&report.wall&&report.avatarSwitch&&report.lodToggle;if(Application.isBatchMode)Application.Quit(pass?0:2);qa=false;
        }
        void OnApplicationFocus(bool focus){if(!focus){stickId=lookId=sprintId=-1;move=stickDelta=Vector2.zero;sprint=false;}}
        void OnDestroy(){if(avatar!=null)avatar.Dispose();if(pixel!=null)Destroy(pixel);}
    }
}
