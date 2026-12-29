using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using System.IO.Compression;
using System.Security.Cryptography;
using UnityEngine;
using UnityEngine.Rendering;
using World159.U04;
using World159.U10;
namespace World159.U15 {
    [Serializable] public sealed class CaptureEntry {
        public string area,view,car,sourceStatus,file,status,error,sha256;
        public float[] eye,target,requestedEye;public int width,height,pixelRange,loadedChunks;
    }
    [Serializable] public sealed class CaptureManifest {
        public string schema="W159_U15_NATIVE_CAPTURE_1",source="Unity offscreen RenderTexture, original captured scene/model assets",sourceHash,mode,createdAt,reason,scope;
        public int planned,ok,failed,unattempted;public float[] playerStart,playerEnd;public CaptureEntry[] captures;
    }
    // Source camera jobs and source model assets; separate camera/studio, no changes to active fleet.
    // Native stage lighting and world streaming remain subject to visual/device verification.
    public sealed class World159CaptureController : MonoBehaviour {
        public World159U04GaragePlayer player;
        const string CatalogPath="World159/U15/capture-jobs";
        const int StudioLayer=31,Width=960,Height=540;
        static readonly Vector3 StudioOrigin=new Vector3(0,-5000,0);
        OriginalCaptureCatalog catalog;FleetData fleet;CaptureJob[] jobs;string mode,folder,reason,variantId;
        readonly List<CaptureEntry> entries=new List<CaptureEntry>();
        readonly List<UnityEngine.Object> studioResources=new List<UnityEngine.Object>();
        Camera camera;RenderTexture target;Texture2D pixels;GameObject studio,variant;ResourceRequest request;
        float[] start;bool canceled;
        public bool Ready=>catalog!=null;
        public bool Busy{get;private set;}
        public int Planned=>jobs?.Length??0;public int Completed=>entries.Count;
        public int Success{get;private set;}
        public string LastZip{get;private set;}public string Status{get;private set;}="";
        public void Initialize(World159U04GaragePlayer p){
            player=p;var asset=Resources.Load<TextAsset>(CatalogPath);if(!asset)return;
            try{var d=JsonUtility.FromJson<OriginalCaptureCatalog>(asset.text);if(d!=null&&d.Valid())catalog=d;else Status="元の撮影台帳の照合に失敗";}
            catch(Exception e){Status=e.Message;}finally{Resources.UnloadAsset(asset);}
        }
        static Vector3 Native(float[] p)=>new Vector3(p[0],p[1],-p[2]);
        static float[] Source(Vector3 p)=>new[]{p.x,p.y,-p.z};
        Vector3 PlayerPosition=>player.driver.Mounted?player.carRoot.transform.position:player.Feet;
        public bool Begin(string kind){
            if(Busy||!player||!player.PlayableReady||!player.driver||!player.view)return false;
            if(player.driver.Transferring||player.parking&&(player.parking.MenuOpen||player.parking.Following||player.State.ParkingState=="parking"||player.State.ParkingState=="retrieving")||player.activities&&player.activities.MenuOpen){Status="搬送・メニュー操作の完了後に撮影してください";return false;}
            if(kind!="test"&&!Ready){Status="元の撮影台帳が未取得";return false;}
            if(kind!="test"&&player.driver.Mounted&&Math.Abs(player.driver.Speed)>.15){Status="停止してから撮影してください";return false;}
            if(kind=="all"&&!player.driver.Outdoor){Status="全エリア撮影は地上へ出庫後に開始できます";return false;}
            try{
                mode=kind;entries.Clear();Success=0;LastZip=null;canceled=false;reason="撮影完了";start=Source(PlayerPosition);
                if(kind=="test"){
                    var t=player.view.transform;jobs=new[]{new CaptureJob{area="test",view="current",label="現在の視点",eye=Source(t.position),target=Source(t.position+t.forward*12),sourceStatus="native-current-camera"}};
                }else if(kind=="compare"){jobs=catalog.compare;fleet=FleetData.Load();}
                else if(kind=="all")jobs=catalog.all;else throw new ArgumentException("Unknown capture mode");
                folder=Path.Combine(Application.persistentDataPath,"WORLD159-Captures",DateTime.UtcNow.ToString("yyyyMMdd_HHmmss_fff")+"_"+kind);
                Directory.CreateDirectory(folder);Busy=true;Status="撮影準備中";StartCoroutine(Run());return true;
            }catch(Exception ex){Status=ex.Message;Busy=false;Cleanup();return false;}
        }
        public void Cancel(){if(Busy){canceled=true;Status="キャンセル待ち";}}
        FleetCar FindCar(string id){foreach(var car in fleet.cars)if(car.id==id)return car;return null;}
        void PrepareCamera(){
            var go=new GameObject("WORLD159 isolated capture camera");camera=go.AddComponent<Camera>();camera.enabled=false;
            camera.CopyFrom(player.view);camera.enabled=false;camera.targetTexture=null;camera.allowMSAA=false;
            target=new RenderTexture(Width,Height,24,RenderTextureFormat.ARGB32){name="WORLD159 capture target",antiAliasing=1};if(!target.Create())throw new InvalidOperationException("RenderTexture creation failed");
            pixels=new Texture2D(Width,Height,TextureFormat.RGB24,false);camera.targetTexture=target;camera.aspect=(float)Width/Height;
        }
        static Color Hex(int v)=>new Color32((byte)(v>>16),(byte)(v>>8),(byte)v,255);
        void Layer(GameObject root){foreach(var t in root.GetComponentsInChildren<Transform>(true))t.gameObject.layer=StudioLayer;}
        Material StudioMaterial(int rgb){
            var shader=Shader.Find("World159/U15/StudioSurface");
            if(!shader)throw new InvalidOperationException("Original studio native shader missing");
            var m=new Material(shader);m.SetColor("_Color",Hex(rgb));studioResources.Add(m);return m;
        }
        void Disc(string name,float inner,float outer,float y,int rgb){
            const int sides=72;var v=new Vector3[(sides+1)*2];var tris=new int[sides*6];
            for(int i=0;i<=sides;i++){float a=2*Mathf.PI*i/sides;v[2*i]=new Vector3(Mathf.Cos(a)*inner,y,Mathf.Sin(a)*inner);v[2*i+1]=new Vector3(Mathf.Cos(a)*outer,y,Mathf.Sin(a)*outer);
                if(i<sides){int k=i*2,j=i*6;tris[j]=k;tris[j+1]=k+2;tris[j+2]=k+1;tris[j+3]=k+1;tris[j+4]=k+2;tris[j+5]=k+3;}}
            var m=new Mesh{name=name};m.vertices=v;m.triangles=tris;m.RecalculateNormals();m.RecalculateBounds();studioResources.Add(m);
            var g=new GameObject(name);g.transform.SetParent(studio.transform,false);g.layer=StudioLayer;g.AddComponent<MeshFilter>().sharedMesh=m;g.AddComponent<MeshRenderer>().sharedMaterial=StudioMaterial(rgb);
        }
        void StudioWall(){
            const int n=64;var vertices=new Vector3[(n+1)*2];var tris=new int[n*6];
            for(int i=0;i<=n;i++){float a=2*Mathf.PI*i/n;var v=new Vector3(Mathf.Cos(a)*18,-1.5f,Mathf.Sin(a)*18);vertices[i*2]=v;vertices[i*2+1]=v+Vector3.up*9;
                if(i<n){int k=i*2,j=i*6;tris[j]=k;tris[j+1]=k+1;tris[j+2]=k+2;tris[j+3]=k+2;tris[j+4]=k+1;tris[j+5]=k+3;}}
            var m=new Mesh{name="Original studio wall dimensions"};m.vertices=vertices;m.triangles=tris;m.RecalculateNormals();m.RecalculateBounds();studioResources.Add(m);
            var g=new GameObject("Studio 18m cylinder");g.transform.SetParent(studio.transform,false);g.layer=StudioLayer;g.AddComponent<MeshFilter>().sharedMesh=m;g.AddComponent<MeshRenderer>().sharedMaterial=StudioMaterial(11057083);
        }
        void StudioLight(string name,Vector3 euler,float intensity){
            var g=new GameObject(name);g.transform.SetParent(studio.transform,false);g.transform.rotation=Quaternion.Euler(euler);g.layer=StudioLayer;
            var l=g.AddComponent<Light>();l.type=LightType.Directional;l.color=Color.white;l.intensity=intensity;l.cullingMask=1<<StudioLayer;l.shadows=LightShadows.None;
        }
        void PrepareStudio(){
            studio=new GameObject("Isolated WORLD159 native comparison studio");studio.transform.position=StudioOrigin;studio.layer=StudioLayer;
            // Original studio floor, ring and cylinder dimensions/colors; native lights are adapted.
            Disc("Studio floor",0,18,-.18f,7833490);Disc("Studio platform",0,3,.001f,11057083);Disc("Source accent ring",2.99f,3.025f,.011f,9884919);StudioWall();
            StudioLight("Comparison key",new Vector3(42,-45,0),1.25f);StudioLight("Comparison fill",new Vector3(28,130,0),.65f);
        }
        string SetupVariant(CaptureJob job,GameObject prefab){
            try{
                var car=FindCar(job.car);if(car==null||!car.available||!prefab)return "元の車種アセットがありません";
                variant=Instantiate(prefab,studio.transform,false);var binding=variant.GetComponent<World159SourceBindings>();
                if(!binding||binding.entries.Length!=car.nodeCount){Destroy(variant);variant=null;return "元データの照合に失敗";}
                variant.transform.localPosition=Vector3.up*(-car.groundMin);Layer(variant);variantId=job.car;
                if(variant.GetComponentsInChildren<Renderer>(false).Length==0){Destroy(variant);variant=null;variantId=null;return "有効な車体メッシュがありません";}
                return null;
            }catch(Exception e){if(variant)Destroy(variant);variant=null;variantId=null;return e.Message;}
        }
        CaptureEntry NewEntry(CaptureJob job)=>new CaptureEntry{area=job.area,view=job.view,car=job.car,sourceStatus=job.sourceStatus,eye=job.eye,target=job.target,requestedEye=job.requestedEye,status="failed"};
        void RecordFailure(CaptureJob job,string error){var e=NewEntry(job);e.error=error;entries.Add(e);}
        static string Hash(byte[] b){using(var h=SHA256.Create())return BitConverter.ToString(h.ComputeHash(b)).Replace("-","").ToLowerInvariant();}
        int PixelRange(){var colors=pixels.GetPixels32();int loR=255,loG=255,loB=255,hiR=0,hiG=0,hiB=0;for(int y=0;y<Height;y+=6)for(int x=0;x<Width;x+=6){var c=colors[y*Width+x];loR=Math.Min(loR,c.r);hiR=Math.Max(hiR,c.r);loG=Math.Min(loG,c.g);hiG=Math.Max(hiG,c.g);loB=Math.Min(loB,c.b);hiB=Math.Max(hiB,c.b);}return Math.Max(hiR-loR,Math.Max(hiG-loG,hiB-loB));}
        void RenderShot(CaptureJob job,int index,Vector3 eye,Vector3 focus){
            var e=NewEntry(job);e.target=Source(focus-(mode=="compare"?StudioOrigin:Vector3.zero));e.loadedChunks=mode=="all"?player.driver.world.CaptureLoaded:0;
            var old=RenderTexture.active;bool fog=RenderSettings.fog;var fogColor=RenderSettings.fogColor;var fogMode=RenderSettings.fogMode;float density=RenderSettings.fogDensity;var ambient=RenderSettings.ambientLight;var ambientMode=RenderSettings.ambientMode;
            var lighting=new List<(Light light,float intensity)>();
            try{
                camera.CopyFrom(player.view);camera.enabled=false;camera.targetTexture=target;camera.aspect=(float)Width/Height;camera.allowMSAA=false;
                if(mode=="compare"){
                    camera.cullingMask=1<<StudioLayer;camera.fieldOfView=40;camera.nearClipPlane=.1f;camera.farClipPlane=85;camera.clearFlags=CameraClearFlags.SolidColor;camera.backgroundColor=Hex(11057083);
                    RenderSettings.fog=false;RenderSettings.ambientMode=AmbientMode.Flat;RenderSettings.ambientLight=new Color(.55f,.55f,.55f);
                }else if(mode=="all"){
                    camera.fieldOfView=53;camera.nearClipPlane=.1f;camera.farClipPlane=3900;
                    bool wet=job.underwater||job.area=="wreck";RenderSettings.fog=true;RenderSettings.fogMode=FogMode.ExponentialSquared;RenderSettings.fogDensity=wet?.025f:.00045f;RenderSettings.fogColor=Hex(wet?1198424:10402253);
                    if(wet){camera.clearFlags=CameraClearFlags.SolidColor;camera.backgroundColor=Hex(1394259);}
                    if(job.night||job.worldTime=="night"){camera.clearFlags=CameraClearFlags.SolidColor;camera.backgroundColor=Hex(0x14253e);RenderSettings.fogColor=Hex(0x21394e);RenderSettings.fogDensity=.0023f;RenderSettings.ambientLight=ambient*.35f;
                        foreach(var l in player.residenceLights??Array.Empty<Light>())if(l&&l.type==LightType.Directional){lighting.Add((l,l.intensity));l.intensity*=.17f;}}
                }
                camera.transform.SetPositionAndRotation(eye,Quaternion.LookRotation(focus-eye,Vector3.up));camera.Render();RenderTexture.active=target;
                pixels.ReadPixels(new Rect(0,0,Width,Height),0,0,false);pixels.Apply(false,false);e.pixelRange=PixelRange();
                if(e.pixelRange<4)throw new InvalidOperationException("単色の撮影結果を除外しました");
                var bytes=pixels.EncodeToPNG();if(bytes==null||bytes.Length<128)throw new InvalidOperationException("PNG encoding failed");
                e.file=OriginalCaptureCatalog.FileName(index,job);File.WriteAllBytes(Path.Combine(folder,e.file),bytes);e.sha256=Hash(bytes);e.width=Width;e.height=Height;e.status="ok";Success++;
            }catch(Exception ex){e.error=ex.Message;e.file=null;if(ex is IOException){reason="撮影保存エラー";canceled=true;}Debug.LogWarning("WORLD159 capture "+job.area+"/"+job.view+": "+ex.Message);}
            finally{foreach(var row in lighting)if(row.light)row.light.intensity=row.intensity;RenderSettings.ambientMode=ambientMode;RenderSettings.ambientLight=ambient;RenderSettings.fog=fog;RenderSettings.fogColor=fogColor;RenderSettings.fogMode=fogMode;RenderSettings.fogDensity=density;RenderTexture.active=old;entries.Add(e);}
        }
        IEnumerator Run(){
            // Wait for the next frame so the initiating touch cannot cancel or move the car.
            yield return null;
            try{
                try{PrepareCamera();if(mode=="compare")PrepareStudio();}catch(Exception e){reason="撮影準備エラー: "+e.Message;canceled=true;}
                int retiredVariants=0;string failedVariant=null,failedReason=null;
                for(int i=0;i<jobs.Length&&!canceled;i++){
                    var job=jobs[i];Status=(i+1)+"/"+jobs.Length+" · "+(job.label??job.area)+" / "+(job.direction??job.view);
                    if(!OriginalCaptureCatalog.ValidJob(job)||job.blocked){RecordFailure(job,"元の撮影視点が無効");continue;}
                    Vector3 eye=Native(job.eye),focus=Native(job.target);
                    if(mode=="compare"){
                        if(failedVariant==job.car){RecordFailure(job,failedReason);continue;}
                        if(!variant||variantId!=job.car){
                            if(variant){variant.SetActive(false);Destroy(variant);variant=null;variantId=null;yield return null;if(++retiredVariants%4==0){yield return Resources.UnloadUnusedAssets();}}
                            request=Resources.LoadAsync<GameObject>("World159/U10/Fleet/"+job.car);
                            while(!request.isDone)yield return null;
                            var prefab=request.asset as GameObject;request=null;if(canceled)break;
                            string fail=SetupVariant(job,prefab);if(fail!=null){failedVariant=job.car;failedReason=fail;RecordFailure(job,fail);yield return null;continue;}
                        }
                        eye+=StudioOrigin;focus+=StudioOrigin;
                    }else if(mode=="all"){
                        var world=player.driver.world;world.BeginCaptureView(eye,focus,PlayerPosition);float until=Time.realtimeSinceStartup+45;
                        while(!world.CaptureReady&&!canceled&&Time.realtimeSinceStartup<until&&world.CaptureError==null&&world.Error==null){
                            world.CaptureTick(Mathf.Min(Time.unscaledDeltaTime,.1f));Status=(i+1)+"/"+jobs.Length+" · "+job.area+" · 地形 "+world.CaptureLoaded+"/"+world.CaptureNeeded;yield return null;
                        }
                        if(canceled)break;
                        if(!world.CaptureReady){RecordFailure(job,world.CaptureError??world.Error??"元の地形読み込みタイムアウト");reason="地形読み込み未完了";break;}
                        if(job.factoryAutoHeight){if(!world.FactoryCaptureHeight(focus,job.factoryWidth,job.factoryDepth,out float maxY)){RecordFailure(job,"元の工場区画の高さを確認できません");yield return null;continue;}focus.y=OriginalCaptureCatalog.FactoryTargetY(maxY);}
                    }
                    if(Vector3.SqrMagnitude(focus-eye)<.0001f){RecordFailure(job,"撮影座標の重複");continue;}
                    yield return new WaitForEndOfFrame();
                    if(!canceled)RenderShot(job,i+1,eye,focus);
                    yield return null; // one readback per frame; never store image payloads in RAM
                }
            }finally{
                if(canceled&&reason=="撮影完了")reason="キャンセル";
                Cleanup();Finish();
            }
        }
        void Cleanup(){
            if(player&&player.driver&&player.driver.world&&player.driver.world.CaptureActive)player.driver.world.EndCaptureView();
            if(camera){camera.targetTexture=null;Destroy(camera.gameObject);camera=null;}
            if(target){target.Release();Destroy(target);target=null;}if(pixels){Destroy(pixels);pixels=null;}
            if(studio){studio.SetActive(false);Destroy(studio);studio=null;}variant=null;variantId=null;
            foreach(var obj in studioResources)if(obj)Destroy(obj);studioResources.Clear();request=null;
        }
        void Finish(){
            try{
                var m=new CaptureManifest{sourceHash=catalog?.sourceHash,mode=mode,createdAt=DateTime.UtcNow.ToString("o"),reason=reason,scope=mode=="all"?"Original coordinates; bounded native scene streaming, factory target height from captured campus":mode=="compare"?"Original 27 models and six camera positions; native studio lighting":"Current native camera",planned=Planned,ok=Success,failed=Completed-Success,unattempted=Planned-Completed,playerStart=start,playerEnd=Source(PlayerPosition),captures=entries.ToArray()};
                var manifest=Path.Combine(folder,"WORLD159_capture_manifest.json");File.WriteAllText(manifest,JsonUtility.ToJson(m,true));
                string zipPath=folder+".zip",temp=zipPath+".tmp";using(var stream=File.Create(temp))using(var archive=new ZipArchive(stream,ZipArchiveMode.Create)){
                    foreach(string file in Directory.GetFiles(folder)){var ze=archive.CreateEntry(Path.GetFileName(file),CompressionLevel.NoCompression);using(var input=File.OpenRead(file))using(var output=ze.Open())input.CopyTo(output);}
                }
                File.Move(temp,zipPath);LastZip=zipPath;Status=reason+" · 成功 "+Success+" / 失敗 "+(Completed-Success)+" / 未撮影 "+(Planned-Completed);
            }catch(Exception ex){Status="撮影保存エラー: "+ex.Message;Debug.LogWarning(Status);}
            finally{Busy=false;}
        }
        void OnApplicationPause(bool paused){if(paused)Cancel();}
        void OnDestroy(){canceled=true;Cleanup();}
    }
}
