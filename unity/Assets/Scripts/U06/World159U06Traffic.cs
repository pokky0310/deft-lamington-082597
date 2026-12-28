using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.SceneManagement;
using World159.U04;
using World159.U05;
namespace World159.U06 {
    [DefaultExecutionOrder(40)]
    public sealed class World159U06Traffic : MonoBehaviour {
        public World159U05Driving driver;
        public World159U04GaragePlayer player;
        public Mesh box;
        public Material[] materials;
        public Material policeMaterial; public TrafficSimulation Simulation=>sim; public Pose? ActivityTarget;
        readonly Matrix4x4[] policeBody=new Matrix4x4[1];
        public int count=18;
        public float step=.16f,simulationRadius=175f,renderRadius=115f,detailRadius=32f;
        public int renderLimit=14;
        readonly List<Agent> visible=new List<Agent>(150); Pose sortCenter;
        int CompareDistance(Agent a,Agent b)=>TrafficSimulation.Distance(sortCenter,a.pose).CompareTo(TrafficSimulation.Distance(sortCenter,b.pose));
        TrafficSimulation sim;World159U06Map map;
        readonly Matrix4x4[][] bodies=new Matrix4x4[6][];
        readonly int[] bodyCounts=new int[6];readonly Matrix4x4[] cabins=new Matrix4x4[150],wheels=new Matrix4x4[600];
        readonly Dictionary<int,Renderer[]> lamps=new Dictionary<int,Renderer[]>();
        readonly Dictionary<int,Phase> shown=new Dictionary<int,Phase>();
        MaterialPropertyBlock lampProps;
        float accumulator;bool bindPending=true;
        public bool MapOpen=>map!=null&&map.Open;
        int mapCorner=1,mapSize=1;
        public int MapCorner=>map!=null?map.Corner:mapCorner;public int MapSize=>map!=null?map.Size:mapSize;
        public void SetMapLayout(int corner,int size){mapCorner=Mathf.Clamp(corner,0,3);mapSize=Mathf.Clamp(size,0,2);if(map!=null)map.SetLayout(mapCorner,mapSize);}
        public void SetTrafficCount(int requested){requested=Mathf.Clamp(requested,0,150);if(sim!=null&&count!=requested)ChangeCount(requested);}
        public int VisibleTrafficCount=>Math.Min(visible.Count,renderLimit);
        public string DebugSummary {get{if(sim==null||sim.cars.Length==0)return "CPU車両 --";var a=sim.cars[0];return "CPU1 "+a.pose.x.ToString("0.0")+","+a.pose.z.ToString("0.0")+" 速度 "+a.v.ToString("0.0")+" · 表示 "+VisibleTrafficCount+"/"+sim.cars.Length;}}
        public string SignalDebugSummary {get{if(sim==null||sim.data.approaches.Length==0)return "信号 --";var a=sim.data.approaches[0];return "信号 "+a.id+" "+sim.SignalPhase(a)+" · 警戒対象 "+(sim.PoliceTargetId<0?"--":sim.PoliceTargetId.ToString());}}
        public bool ConsumeMapTouch(Vector2 p)=>driver&&driver.Outdoor&&map!=null&&map.Consume(p);
        static Pose Source(Vector3 p,double yaw=0)=>new Pose(p.x,-p.z,yaw);
        static Quaternion Rot(double yaw)=>Quaternion.Euler(0,(float)(180-yaw*Mathf.Rad2Deg),0);
        static Matrix4x4 Box(double x,float y,double z,double yaw,float sx,float sy,float sz)=>Matrix4x4.TRS(new Vector3((float)x,y,(float)-z),Rot(yaw),new Vector3(sx,sy,sz));
        void Awake(){
            for(int i=0;i<6;i++)bodies[i]=new Matrix4x4[150];
            var asset=Resources.Load<TextAsset>("World159/U06/traffic");
            if(!asset||!box||materials==null||materials.Length!=8){Debug.LogError("U06 original traffic assets missing");enabled=false;return;}
            try{var data=JsonUtility.FromJson<TrafficData>(asset.text);sim=new TrafficSimulation(data,count);lampProps=new MaterialPropertyBlock();SceneManager.sceneLoaded+=SceneLoaded;SceneManager.sceneUnloaded+=SceneUnloaded;}
            catch(Exception e){Debug.LogException(e);enabled=false;}
        }
        void SceneLoaded(Scene s,LoadSceneMode m){bindPending=true;}
        void SceneUnloaded(Scene s){bindPending=true;}
        void Bind(){
            bindPending=false;lamps.Clear();shown.Clear();
            var tables=FindObjectsByType<World159SourceBindings>(FindObjectsInactive.Include,FindObjectsSortMode.None);
            foreach(var a in sim.data.approaches){
                if(a.lamps==null||a.lamps.Length!=3)continue;
                foreach(var table in tables){var result=new Renderer[3];bool complete=true;for(int i=0;i<3;i++){if(!table.TryGetSourceTransform(a.lamps[i],out var n)||!(result[i]=n.GetComponent<Renderer>())){complete=false;break;}}
                    if(complete){lamps[a.id]=result;break;}}
            }
        }
        void Lights(){
            foreach(var a in sim.data.approaches){var phase=sim.SignalPhase(a);if(!lamps.TryGetValue(a.id,out var nodes)||(shown.TryGetValue(a.id,out var old)&&old==phase))continue;shown[a.id]=phase;
                for(int i=0;i<3;i++){if(!nodes[i])continue;bool on=(i==0&&phase==Phase.Red)||(i==1&&phase==Phase.Yellow)||(i==2&&phase==Phase.Green);Color color=on?(i==0?new Color(1,.21f,.25f):i==1?new Color(1,.73f,.17f):new Color(.14f,.96f,.42f)):new Color(.145f,.19f,.21f);nodes[i].GetPropertyBlock(lampProps);lampProps.SetColor("_BaseColor",color);lampProps.SetColor("_Color",color);lampProps.SetColor("_EmissionColor",on?color*.65f:Color.black);nodes[i].SetPropertyBlock(lampProps);}
            }
        }
        public bool Blocks(Vector3 from,Vector3 to,Quaternion r){
            if(sim==null||!driver.Outdoor||!driver.LandDriving||from.y>2.4f)return false;
            Vector3 f=r*Vector3.back;double angle=Math.Atan2(f.x,-f.z);return sim.Blocks(Source(from,angle),Source(to,angle));
        }
        void LateUpdate(){
            if(sim==null||!driver||!player)return;
            float dt=Mathf.Min(Time.deltaTime,.1f);sim.AdvanceClock(dt);
            if(!driver.Outdoor){accumulator=0;map?.Close();return;}
            if(bindPending)Bind();Lights();if(map==null){try{map=new World159U06Map(sim.data.map);map.SetLayout(mapCorner,mapSize);map.CustomRect=rect=>player&&player.settings?player.settings.MapRect(rect):rect;map.CustomOpacity=()=>player&&player.settings?player.settings.MapOpacity:1;}catch(Exception e){Debug.LogException(e);enabled=false;return;}}
            Vector3 focus=driver.Mounted?driver.car.transform.position:player.Feet;var center=Source(focus);Pose? obstacle=driver.Mounted&&driver.LandDriving&&focus.y<2.4f?center:(Pose?)null;
            accumulator+=dt;while(accumulator>=step){sim.Step(step,center,simulationRadius,obstacle);accumulator-=step;}
            Array.Clear(bodyCounts,0,bodyCounts.Length);int cabin=0,wheel=0,policeCount=0;
            visible.Clear();sortCenter=center;foreach(var c in sim.cars)if(TrafficSimulation.Distance(center,c.pose)<renderRadius)visible.Add(c);visible.Sort(CompareDistance);
            for(int n=0;n<Math.Min(visible.Count,renderLimit);n++){var c=visible[n];double dist=TrafficSimulation.Distance(center,c.pose);
                double a=step>0?Mathf.Clamp01(accumulator/step):1;var p=new Pose(c.previous.x+(c.pose.x-c.previous.x)*a,c.previous.z+(c.pose.z-c.previous.z)*a,c.pose.yaw);
                double s=Math.Cos(p.yaw),q=Math.Sin(p.yaw);int index=c.id%6;var body=Box(p.x,.745f,p.z,p.yaw,1.64f,.77f,3.58f+c.id%4*.13f);if(c.id==sim.PoliceTargetId&&policeMaterial){policeBody[0]=body;policeCount=1;}else bodies[index][bodyCounts[index]++]=body;
                if(dist>detailRadius)continue;cabins[cabin++]=Box(p.x-.15*q,1.295f,p.z-.15*s,p.yaw,1.39f,.48f,1.76f);
                for(int i=-1;i<=1;i+=2)for(int j=-1;j<=1;j+=2){double x=i*.79,z=j*1.14;wheels[wheel++]=Box(p.x+x*s+z*q,.445f,p.z-x*q+z*s,p.yaw,.21f,.52f,.55f);}
            }
            for(int i=0;i<6;i++)Draw(materials[i],bodies[i],bodyCounts[i]);Draw(policeMaterial,policeBody,policeCount);Draw(materials[6],cabins,cabin);Draw(materials[7],wheels,wheel);
        }
        void Draw(Material m,Matrix4x4[] matrices,int n){if(n>0&&m)Graphics.DrawMeshInstanced(box,0,m,matrices,n,null,ShadowCastingMode.Off,true,gameObject.layer,null,LightProbeUsage.Off);}
        void ChangeCount(int n){if(sim==null)return;var replacement=new TrafficSimulation(sim.data,n,driver.Mounted?Source(driver.car.transform.position):(Pose?)null);replacement.AdvanceClock(sim.Time);sim=replacement;count=n;accumulator=0;}
        void OnGUI(){if(map==null||!driver||!driver.Outdoor||player&&player.settings&&player.settings.SuppressGameHud)return;map.Draw(Source(driver.Mounted?driver.car.transform.position:player.Feet),sim,ChangeCount,ActivityTarget);}
        void OnDestroy(){SceneManager.sceneLoaded-=SceneLoaded;SceneManager.sceneUnloaded-=SceneUnloaded;map?.Dispose();}
    }
}
