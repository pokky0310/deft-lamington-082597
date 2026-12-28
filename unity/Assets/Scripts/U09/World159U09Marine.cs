using System;
using System.Collections.Generic;
using System.IO;
using System.Threading.Tasks;
using UnityEngine;
using UnityEngine.Rendering;
using World159.U04;
using World159.U05;
using World159.U07;
namespace World159.U09 {
    [Serializable] public sealed class MarineSourceMesh {public string role,sourceGeometry,sourceNode;public float[] positions,normals,colors,tint,emissive;public int[] indices;public float emissiveIntensity,roughness;}
    [Serializable] public sealed class MarineSourceBatch {public string area,sourceNode;public int model,count;public float[] matrices;}
    [Serializable] public sealed class MarineSourceMeshes {public string schema;public MarineSourceMesh[] models;public MarineSourceBatch[] batches;}
    [DefaultExecutionOrder(100)]
    public sealed class World159U09Marine : MonoBehaviour {
        public World159U04GaragePlayer player;public World159U05Driving driver;
        public Mesh[] meshes;public Material[] materials;public Material bedMaterial,particleMaterial;public Mesh particleMesh;
        public MarineSourceBatch[] decorBatches;
        public bool Ready=>water!=null;public int FishCount{get;private set;}public bool Underwater{get;private set;}
        public MarineGrid Water=>water;
        public int RequestedFishCount=>budget;
        public void SetFishBudget(int requested){budget=Mathf.Clamp(requested,0,192);fishClock=.16f;}
        MarineConfig config;MarineGrid water;FishSampler fish;
        bool loadStarted,loadFailed,lampOn=true;Task<MarineGrid> decoding;ResourceRequest pending;byte[][] compressed;int partIndex;
        readonly Matrix4x4[][] fishMatrices=new Matrix4x4[12][];readonly int[] fishCounts=new int[12];Matrix4x4[][] decorMatrices;
        readonly Matrix4x4[] particles=new Matrix4x4[24];readonly Vector3[] particlePositions=new Vector3[24];int particleCount,budget=48;
        float fishClock,particleClock,bedClock;double clock;Light lamp;
        bool savedFog;FogMode savedMode;Color savedColor,savedBackground;float savedDensity;bool atmosphere;
        readonly Dictionary<long,BedTile> beds=new Dictionary<long,BedTile>();readonly List<long> stale=new List<long>();
        sealed class BedTile {public int x,z;public Mesh mesh;public GameObject obj;}
        GUIStyle hud,button;float guiScale;
        void Awake(){
            try{
                if(!player||!driver||meshes==null||meshes.Length!=18||materials==null||materials.Length!=18||decorBatches==null||decorBatches.Length!=14||!bedMaterial||!particleMaterial||!particleMesh)throw new InvalidOperationException("U09 source assembly unavailable");
                var a=Resources.Load<TextAsset>("World159/U09/marine-config");if(!a)throw new InvalidDataException("Marine config unavailable");
                config=JsonUtility.FromJson<MarineConfig>(a.text);config.Validate();budget=Math.Min(192,Math.Max(0,config.defaultFish));for(int i=0;i<12;i++)fishMatrices[i]=new Matrix4x4[192];
                decorMatrices=new Matrix4x4[decorBatches.Length][];
                for(int i=0;i<decorBatches.Length;i++){var b=decorBatches[i];if(b.matrices.Length!=b.count*16||b.model<12||b.model>=18)throw new InvalidOperationException("Original instance layout mismatch");var list=new Matrix4x4[b.count];for(int j=0;j<list.Length;j++){Matrix4x4 m=new Matrix4x4();for(int col=0;col<4;col++)for(int row=0;row<4;row++)m[row,col]=b.matrices[j*16+col*4+row]*(row==2?-1:1)*(col==2?-1:1);list[j]=m;}decorMatrices[i]=list;}
            }catch(Exception e){Debug.LogException(e);loadFailed=true;enabled=false;}
        }
        // Read compressed data after departure, not during the original garage first frame. Decompress managed bytes off the render thread.
        void BeginLoad(){loadStarted=true;compressed=new byte[config.waterParts.Length][];partIndex=0;pending=Resources.LoadAsync<TextAsset>("World159/U09/"+config.waterParts[0]);}
        void PollLoad(){
            if(loadFailed||Ready)return;if(!loadStarted){if(driver.Outdoor)BeginLoad();return;}
            if(pending!=null&&pending.isDone){var asset=pending.asset as TextAsset;if(!asset){loadFailed=true;Debug.LogError("U09 water part missing");return;}compressed[partIndex]=asset.bytes;Resources.UnloadAsset(asset);partIndex++;pending=null;
                if(partIndex<compressed.Length)pending=Resources.LoadAsync<TextAsset>("World159/U09/"+config.waterParts[partIndex]);
                else{var bytes=compressed;compressed=null;decoding=Task.Run(()=>new MarineGrid(bytes));}}
            if(decoding!=null&&decoding.IsCompleted){if(decoding.IsFaulted||decoding.IsCanceled){loadFailed=true;Debug.LogError("U09 water decode failed "+decoding.Exception);decoding=null;return;}water=decoding.Result;decoding=null;
                for(int i=0;i<4;i++)if(water.Counts[i]!=config.counts[i]){water=null;loadFailed=true;Debug.LogError("U09 water inventory checksum mismatch");return;}
                fish=new FishSampler(water,new FishModel(water,config));
                // Switch only while on stable land; if already at sea the old safe U07 query remains until land return.
                Debug.Log("U09 original 2m water grid ready; native device QA still required.");
            }
        }
        bool bound;
        static FishPlayer Source(Vector3 p)=>new FishPlayer(p.x,p.y,-p.z);
        static Vector3 Native(FishPose p)=>new Vector3((float)p.x,(float)p.y,(float)-p.z);
        static long Key(int x,int z)=>((long)x<<32)|(uint)z;
        static int Distance(int x,int z,int xx,int zz)=>Math.Max(Math.Abs(x-xx),Math.Abs(z-zz));
        void MakeBed(int tx,int tz){
            long key=Key(tx,tz);int step=tz*64>=640?8:2,n=64/step+1;
            var v=new Vector3[n*n];var colors=new Color[n*n];var wet=new bool[n*n];var idx=new List<int>((n-1)*(n-1)*6);
            for(int j=0;j<n;j++)for(int i=0;i<n;i++){int k=j*n+i;double x=tx*64+i*step,z=tz*64+j*step;
                wet[k]=water.Node((int)((x-water.X0)/water.Step),(int)((z-water.Z0)/water.Step),out var w);
                v[k]=new Vector3(i*step,wet[k]?(float)w.Bottom:0,-j*step);MarineVisualRules.BedColor(w.kind,x,z,out double r,out double g,out double b);
                var c=new Color((float)r,(float)g,(float)b,1);colors[k]=QualitySettings.activeColorSpace==ColorSpace.Linear?c:c.gamma;
                if(i>0&&j>0){int a=k-n-1,d=k-n,e=k-1;if(wet[a]&&wet[e]&&wet[d]){idx.Add(a);idx.Add(d);idx.Add(e);}if(wet[d]&&wet[e]&&wet[k]){idx.Add(d);idx.Add(k);idx.Add(e);}}
            }
            if(idx.Count==0){beds.Add(key,new BedTile{x=tx,z=tz});return;}
            var mesh=new Mesh{name="Original sampled seabed "+tx+":"+tz};mesh.vertices=v;mesh.colors=colors;mesh.SetTriangles(idx,0);mesh.RecalculateNormals();mesh.RecalculateBounds();
            var obj=new GameObject(mesh.name);obj.transform.position=new Vector3(tx*64,0,-tz*64);obj.transform.SetParent(transform,true);obj.AddComponent<MeshFilter>().sharedMesh=mesh;
            var r0=obj.AddComponent<MeshRenderer>();r0.sharedMaterial=bedMaterial;r0.shadowCastingMode=ShadowCastingMode.Off;r0.receiveShadows=false;obj.SetActive(Underwater);
            beds.Add(key,new BedTile{x=tx,z=tz,mesh=mesh,obj=obj});
        }
        void Beds(FishPlayer eye,bool prewarm,float dt){
            if(!Underwater&&!prewarm){foreach(var tile in beds.Values)if(tile.obj&&tile.obj.activeSelf)tile.obj.SetActive(false);bedClock+=dt;if(bedClock>2){ClearBeds();bedClock=0;}return;}
            bedClock=0;int x=(int)Math.Floor(eye.x/64),z=(int)Math.Floor(eye.z/64);bool done=false;
            for(int radius=0;radius<=1&&!done;radius++)for(int j=-radius;j<=radius&&!done;j++)for(int i=-radius;i<=radius;i++){
                if(Distance(i,j,0,0)!=radius||beds.ContainsKey(Key(x+i,z+j)))continue;MakeBed(x+i,z+j);done=true;break;}
            stale.Clear();foreach(var kv in beds){var tile=kv.Value;int d=Distance(tile.x,tile.z,x,z);if(d>3){stale.Add(kv.Key);continue;}bool visible=Underwater&&d<=1;if(tile.obj&&tile.obj.activeSelf!=visible)tile.obj.SetActive(visible);}
            foreach(long k in stale){var tile=beds[k];if(tile.obj)Destroy(tile.obj);if(tile.mesh)Destroy(tile.mesh);beds.Remove(k);}
        }
        void ClearBeds(){foreach(var tile in beds.Values){if(tile.obj)Destroy(tile.obj);if(tile.mesh)Destroy(tile.mesh);}beds.Clear();}
        void SetAtmosphere(MarineWater w,Vector3 eye){
            var view=player.view;if(!atmosphere){savedFog=RenderSettings.fog;savedMode=RenderSettings.fogMode;savedColor=RenderSettings.fogColor;savedDensity=RenderSettings.fogDensity;savedBackground=view.backgroundColor;atmosphere=true;}
            MarineVisualRules.Atmosphere(w.surface-eye.y,out double r,out double g,out double b,out double density,out double tint);
            Color bg=new Color((float)r,(float)g,(float)b),br=new Color32(64,143,26,255);int rgb=4230810;br=new Color32((byte)(rgb>>16),(byte)(rgb>>8),(byte)rgb,255);
            Color fog=Color.Lerp(bg,br.linear,(float)tint);RenderSettings.fog=true;RenderSettings.fogMode=FogMode.ExponentialSquared;RenderSettings.fogDensity=(float)density;RenderSettings.fogColor=fog.gamma;view.backgroundColor=bg.gamma;
        }
        void RestoreAtmosphere(bool exterior){if(!atmosphere)return;RenderSettings.fogMode=savedMode;if(exterior){RenderSettings.fog=savedFog;RenderSettings.fogColor=savedColor;RenderSettings.fogDensity=savedDensity;if(player.view)player.view.backgroundColor=savedBackground;}atmosphere=false;}
        void UpdateLamp(bool dive){if(dive&&lampOn&&!lamp){var go=new GameObject("Original-style underwater lamp");go.transform.SetParent(driver.car.transform,false);go.transform.localPosition=new Vector3(0,.07f,-1.66f);go.transform.localRotation=Quaternion.LookRotation(new Vector3(0,-.07f,-1));lamp=go.AddComponent<Light>();lamp.type=LightType.Spot;lamp.range=28;lamp.spotAngle=.86f*Mathf.Rad2Deg;lamp.innerSpotAngle=.38f*Mathf.Rad2Deg;lamp.shadows=LightShadows.None;int color=10676991;lamp.color=new Color32((byte)(color>>16),(byte)(color>>8),(byte)color,255);lamp.intensity=3.5f;}
            if(lamp){lamp.enabled=dive&&lampOn&&driver.car.transform.position.y<-.04f;Shader.SetGlobalVector("_W159MarineLampPosition",lamp.transform.position);Shader.SetGlobalVector("_W159MarineLampDirection",lamp.transform.forward);Shader.SetGlobalFloat("_W159MarineLampStrength",lamp.enabled?3.5f:0);}
        }
        void UpdateFish(FishPlayer p,Vector3 eye,bool active,float dt){
            fishClock+=dt;if(!active){if(FishCount>0||fish.Active){fish.Sample(p,false,0,clock);Array.Clear(fishCounts,0,fishCounts.Length);FishCount=0;}fishClock=.16f;return;}
            if(fishClock<.16f)return;fishClock=0;Array.Clear(fishCounts,0,fishCounts.Length);
            var list=fish.Sample(p,true,budget,clock);FishCount=list.Count;
            foreach(var f in list){var pose=f.p;Vector3 pos=Native(pose);int lod=(pos-eye).sqrMagnitude>34*34?1:0,k=pose.type*2+lod;float scale=(float)(FishModel.Scale[pose.type]*Math.Max(.015,f.fade));var rot=Quaternion.AngleAxis((float)(-pose.yaw*Mathf.Rad2Deg),Vector3.up)*Quaternion.AngleAxis((float)(.065*Math.Sin(clock+f.seed.phase)*Mathf.Rad2Deg),Vector3.forward);
                fishMatrices[k][fishCounts[k]++]=Matrix4x4.TRS(pos,rot,Vector3.one*scale);}
        }
        void Draw(Mesh m,Material mat,Matrix4x4[] rows,int n){
            if(n<=0||!m||!mat)return;
            if(SystemInfo.supportsInstancing)Graphics.DrawMeshInstanced(m,0,mat,rows,n,null,ShadowCastingMode.Off,false,gameObject.layer,null,LightProbeUsage.Off);
            else for(int j=0;j<n;j++)Graphics.DrawMesh(m,rows[j],mat,gameObject.layer);
        }
        void DrawDecor(FishPlayer eye){
            for(int i=0;i<decorBatches.Length;i++){var b=decorBatches[i];double x,z;if(b.area=="BLUE COAST"&&config.refs.port!=null){x=config.refs.port.x+106;z=config.refs.port.shore+72;}else if(b.area=="ABYSS-9 wreck"&&config.refs.wreck!=null){x=config.refs.wreck.x-45;z=config.refs.wreck.z+18;}else if(b.area=="ABYSS-9 relay"&&config.refs.relay!=null){x=config.refs.relay.x+43;z=config.refs.relay.z+24;}else continue;
                if((x-eye.x)*(x-eye.x)+(z-eye.z)*(z-eye.z)<185*185)Draw(meshes[b.model],materials[b.model],decorMatrices[i],b.count);}
        }
        void DrawParticles(FishPlayer eye,Quaternion rot,float dt){
            particleClock+=dt;if(particleClock>=.083f){particleClock=0;particleCount=0;for(int i=0;i<24;i++){MarineVisualRules.Particle(i,clock,eye,water,out double x,out double y,out double z);if(y<eye.y-100)continue;particlePositions[particleCount++]=new Vector3((float)x,(float)y,(float)-z);}}
            for(int i=0;i<particleCount;i++)particles[i]=Matrix4x4.TRS(particlePositions[i],rot,Vector3.one*.105f);
            Draw(particleMesh,particleMaterial,particles,particleCount);
        }
        void LateUpdate(){
            float dt=Mathf.Min(Time.deltaTime,.1f);clock+=dt;PollLoad();
            if(!Ready)return;
            if(!bound&&driver.MorphAvailable&&driver.Outdoor&&driver.LandDriving){driver.morph.BindMarineWater(water);bound=true;}
            bool outside=driver.Outdoor&&player.view;bool dive=outside&&driver.Mounted&&driver.MorphAvailable&&driver.morph.Mode==NexusMode.Dive;
            Vector3 eye=player.view?player.view.transform.position:Vector3.zero;var cam=Source(eye);var p=Source(driver.Mounted?driver.car.transform.position:player.Feet);
            MarineWater w=default;bool camWet=outside&&water.Sample(cam.x,cam.z,out w);Underwater=camWet&&eye.y<w.surface-.055&&eye.y>w.Bottom+.02;
            bool fishActive=outside&&water.Sample(p.x,p.z,out var pw)&&(dive||(camWet&&eye.y<pw.surface-.12));
            if(Underwater)SetAtmosphere(w,eye);else RestoreAtmosphere(outside);
            UpdateLamp(dive);Beds(cam,camWet&&eye.y<w.surface+2.2&&w.depth>.7,dt);UpdateFish(p,eye,fishActive,dt);
            if(fishActive){for(int i=0;i<12;i++)if(fishCounts[i]>0){materials[i].SetFloat("_MarineTime",(float)clock);Draw(meshes[i],materials[i],fishMatrices[i],fishCounts[i]);}}
            if(Underwater){DrawDecor(cam);DrawParticles(cam,player.view.transform.rotation,dt);}else{particleCount=0;particleClock=.1f;}
        }
        bool DiveMode()=>driver&&driver.Outdoor&&driver.Mounted&&driver.MorphAvailable&&driver.morph.Mode==NexusMode.Dive;
        Rect Control(int i){var s=Screen.safeArea;float k=Mathf.Max(.7f,Mathf.Min(s.width/844,s.height/390));return new Rect(s.x+14*k,Screen.height-s.yMax+(99+i*35)*k,126*k,31*k);}
        public bool Consume(Vector2 p){if(!DiveMode()||driver.traffic&&driver.traffic.MapOpen||player.activities&&player.activities.MenuOpen)return false;if(Control(0).Contains(p)){lampOn=!lampOn;return true;}if(Control(1).Contains(p)){SetFishBudget(budget>0?0:48);return true;}return false;}
        void Update(){if(DiveMode()&&Input.GetKeyDown(KeyCode.L))lampOn=!lampOn;}
        void OnGUI(){if(Event.current.type!=EventType.Repaint)return;if(!DiveMode()||driver.traffic&&driver.traffic.MapOpen||player.activities&&player.activities.MenuOpen||player&&player.settings&&player.settings.SuppressGameHud)return;float k=Mathf.Max(.7f,Mathf.Min(Screen.safeArea.width/844,Screen.safeArea.height/390));if(hud==null||Mathf.Abs(k-guiScale)>.001f){guiScale=k;hud=new GUIStyle(GUI.skin.label){fontSize=Mathf.RoundToInt(13*k),normal={textColor=Color.white}};button=new GUIStyle(hud){alignment=TextAnchor.MiddleCenter};}
            string[] labels={lampOn?"水中ライト ON":"水中ライト OFF","魚 "+FishCount+" / "+budget};for(int i=0;i<2;i++){var rect=Control(i);GUI.color=new Color(.06f,.16f,.20f,.85f);GUI.DrawTexture(rect,Texture2D.whiteTexture);GUI.color=Color.white;GUI.Label(rect,labels[i],button);}
            if(!Ready)GUI.Label(new Rect(Control(0).x,Control(1).yMax,220*k,24*k),loadFailed?"水中データ読み込み失敗":"水中データ読み込み中",hud);
        }
        void OnDestroy(){Shader.SetGlobalFloat("_W159MarineLampStrength",0);if(atmosphere)RestoreAtmosphere(true);ClearBeds();if(lamp)Destroy(lamp.gameObject);}
    }
}
