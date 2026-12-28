using System;
using System.IO;
using System.Linq;
using System.Collections.Generic;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.SceneManagement;
using World159.U04;
namespace World159.Editor {
    // Stage scene from the actual original capture. No procedural replacement buildings or cars.
    public static class World159U04SceneBuilder {
        const string Folder="Assets/Scenes/U04",Assets="Assets/Models/World159/Captured",Stage=Folder+"/GarageResidence.unity",Residence=Folder+"/Residence.unity";
        static void PrepareFolder(){
            if(!AssetDatabase.IsValidFolder(Folder))AssetDatabase.CreateFolder("Assets/Scenes","U04");
        }
        static GameObject NativePrefab(string file){
            string input=Assets+"/"+file,output=Path.ChangeExtension(input,".native.prefab").Replace('\\','/');
            if(!File.Exists(input)||!File.Exists(Path.ChangeExtension(input,".binding.json")))throw new FileNotFoundException("Source GLB or binding not staged",input);
            if(AssetDatabase.LoadAssetAtPath<GameObject>(output)==null)World159CapturedSubtreeEditor.CreatePrefab(input);
            var asset=AssetDatabase.LoadAssetAtPath<GameObject>(output);if(asset==null)throw new InvalidDataException("Prefab import failed "+file);
            var table=asset.GetComponent<World159SourceBindings>();if(table==null||table.entries==null||table.entries.Length==0)throw new InvalidDataException("Source binding missing "+file);
            return (GameObject)PrefabUtility.InstantiatePrefab(asset);
        }
        static World159SourceBindings.Entry Named(GameObject root,string name){
            var a=root.GetComponent<World159SourceBindings>().entries.Where(x=>x.originalName==name).ToArray();
            if(a.Length!=1)throw new InvalidDataException($"Original node '{name}' matched {a.Length} sources");
            return a[0];
        }
        static Light[] Lights(NativeSceneIndex.SceneRow source,Vector3 offset,string label){
            var root=new GameObject(label+" original lights");var ret=new List<Light>();
            foreach(var l in source.lighting??Array.Empty<NativeSceneIndex.Lamp>()){
                if(!l.visible)continue;
                var color=new Color(l.color.x,l.color.y,l.color.z);
                if(l.type=="HemisphereLight"){
                    // Unity has no Three.js HemisphereLight; this is a documented ambient translation.
                    RenderSettings.ambientMode=AmbientMode.Trilight;RenderSettings.ambientSkyColor=color*l.intensity;RenderSettings.ambientGroundColor=new Color(l.groundColor.x,l.groundColor.y,l.groundColor.z)*l.intensity;RenderSettings.ambientEquatorColor=Color.Lerp(RenderSettings.ambientGroundColor,RenderSettings.ambientSkyColor,.5f);continue;
                }
                var go=new GameObject(string.IsNullOrEmpty(l.name)?l.type:l.name);go.transform.SetParent(root.transform,false);go.transform.position=l.position+offset;
                var lamp=go.AddComponent<Light>();lamp.type=l.type=="DirectionalLight"?LightType.Directional:l.type=="SpotLight"?LightType.Spot:LightType.Point;lamp.color=color;lamp.intensity=Mathf.Max(0,l.intensity);
                if(lamp.type!=LightType.Directional)lamp.range=l.distance>0?l.distance:30;
                if(lamp.type==LightType.Spot)lamp.spotAngle=l.angle*2*Mathf.Rad2Deg;
                if(lamp.type!=LightType.Point){Vector3 dir=l.target+offset-go.transform.position;if(dir.sqrMagnitude>.0001f)go.transform.rotation=Quaternion.LookRotation(dir);}
                lamp.shadows=LightShadows.None;ret.Add(lamp);
            }
            return ret.ToArray();
        }
        static void Fog(NativeSceneIndex.SceneRow s){
            RenderSettings.fog=s.hasFog;RenderSettings.fogMode=FogMode.ExponentialSquared;RenderSettings.fogDensity=s.fogDensity;RenderSettings.fogColor=new Color(s.fogColor.x,s.fogColor.y,s.fogColor.z);
        }
        static World159U04GaragePlayer.Door[] DoorBindings(GameObject garage,Transform cabin){
            var table=garage.GetComponent<World159SourceBindings>();var rows=table.entries;var ret=new List<World159U04GaragePlayer.Door>();
            bool DoorGroup(World159SourceBindings.Entry e)=>e.node.childCount>0&&Mathf.Abs(e.expectedPositionMirrorZ.x)>.25f&&Mathf.Abs(e.expectedPositionMirrorZ.x)<1.05f;
            foreach(var row in rows.Where(e=>e.node.parent==cabin&&DoorGroup(e))){
                var r=row.node.GetComponentInChildren<Renderer>(true);if(r==null)throw new InvalidDataException("Source cabin door renderer missing");
                ret.Add(new World159U04GaragePlayer.Door{node=row.node,sign=row.expectedPositionMirrorZ.x<0?-1:1,end=r.bounds.center.z<cabin.position.z?1:-1});
            }
            if(ret.Count!=4)throw new InvalidDataException("Expected four original cabin door leaves, got "+ret.Count);
            var lift=Named(garage,"Passenger lift / 1F B1 B2 B3").node;
            foreach(var landing in rows.Where(e=>e.node.parent==lift&&Mathf.Abs(e.expectedPositionMirrorZ.z+49.96f)<.02f)){
                foreach(var door in rows.Where(e=>e.node.parent==landing.node&&DoorGroup(e)))ret.Add(new World159U04GaragePlayer.Door{node=door.node,sign=door.expectedPositionMirrorZ.x<0?-1:1,level=landing.expectedPositionMirrorZ.y,landing=true});
            }
            if(ret.Count!=10)throw new InvalidDataException("Expected four cabin and six landing leaves, got "+ret.Count);
            return ret.ToArray();
        }
        [MenuItem("WORLD159/U04/Assemble original garage and residence")]
        public static void BuildGarage(){
            if(!EditorApplication.isPlaying&&!EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo())return;
            var index=NativeSceneIndex.Load();var mechanics=MechanicsData.Load();PrepareFolder();
            if(File.Exists(Stage))throw new InvalidOperationException("Existing U04 stage preserved; explicit rebuild required");
            if(File.Exists(Residence))throw new InvalidOperationException("Existing residence scene preserved");
            var home=EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Single);
            var residence=NativePrefab("OriginalResidenceRuntime.glb");residence.name="Original cliff residence";
            if(residence.GetComponent<World159SourceBindings>().entries.Length!=5053)throw new InvalidDataException("Original residence count mismatch");
            var physics=World159U04CollisionEditor.Create(mechanics);
            var anchor=new GameObject("U04 additive residence source").AddComponent<World159U04ResidenceAnchor>();
            anchor.geometryRoot=residence;anchor.physicsRoot=physics;anchor.lights=Lights(index.scenes[0],Vector3.zero,"Residence");Fog(index.scenes[0]);
            foreach(var l in anchor.lights)l.enabled=false;residence.SetActive(false);
            if(!EditorSceneManager.SaveScene(home,Residence))throw new IOException("Residence scene save failed");
            var deckScenes=new List<EditorBuildSettingsScene>();
            foreach(var d in index.deferredDeckAssets){
                string name=d.level==-12?"GarageB2":d.level==-20?"GarageB3":"GarageB4",path=Folder+"/"+name+".unity";
                if(File.Exists(path))throw new InvalidOperationException("Existing storage scene preserved "+path);
                var deckScene=EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Single);var deck=NativePrefab(d.filename);deck.transform.position=mechanics.GarageOrigin;
                var table=deck.GetComponent<World159SourceBindings>();if(table.entries.Length!=d.nodes||!table.TryGetSourceTransform(d.sourceRoot,out var actual))throw new InvalidDataException("Original storage deck binding mismatch");
                var deckAnchor=new GameObject("Deferred original storage deck").AddComponent<World159U04StorageAnchor>();deckAnchor.level=d.level;deckAnchor.sourceRoot=actual.gameObject;actual.gameObject.SetActive(false);
                if(!EditorSceneManager.SaveScene(deckScene,path))throw new IOException("Storage scene write failed");
                if(d.level!=-28)deckScenes.Add(new EditorBuildSettingsScene(path,true)); // B4 reserved for later original parking system.
            }
            var scene=EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Single);
            var garage=NativePrefab(index.startupGarageAsset);garage.name="Original initial garage and lift";garage.transform.position=mechanics.GarageOrigin;
            if(garage.GetComponent<World159SourceBindings>().entries.Length!=index.startupGarageNodes)throw new InvalidDataException("Original startup garage count mismatch");
            var car=NativePrefab(index.startupCarAsset);car.name="Original visible startup car";car.transform.SetPositionAndRotation(mechanics.CarSpawn,mechanics.CarRotation);
            if(car.GetComponent<World159SourceBindings>().entries.Length!=index.startupCarNodes)throw new InvalidDataException("Original active car count mismatch");
            var camera=new GameObject("Native player camera").AddComponent<Camera>();camera.tag="MainCamera";camera.allowHDR=false;camera.allowMSAA=false;camera.clearFlags=CameraClearFlags.SolidColor;camera.backgroundColor=new Color(index.scenes[4].background.x,index.scenes[4].background.y,index.scenes[4].background.z);
            camera.gameObject.AddComponent<AudioListener>();
            var motor=new GameObject("U04 native game").AddComponent<World159U04GaragePlayer>();
            motor.garageRoot=garage;motor.carRoot=car;motor.view=camera;
            motor.cabin=Named(garage,"Shared through-car passenger elevator").node;motor.doors=DoorBindings(garage,motor.cabin);
            motor.garageLights=Lights(index.scenes[4],mechanics.GarageOrigin,"Garage");Fog(index.scenes[4]);
            if(!EditorSceneManager.SaveScene(scene,Stage))throw new IOException("Scene save failed");
            EditorBuildSettings.scenes=new[]{new EditorBuildSettingsScene(Stage,true),new EditorBuildSettingsScene(Residence,true)}.Concat(deckScenes).ToArray();
            AssetDatabase.SaveAssets();Debug.Log("U04_GARAGE_STAGE_ASSEMBLY_PASS: actual source nodes, collision proxies and native controller. Rendering/playability not asserted until Play Mode QA.");
        }
        [MenuItem("WORLD159/U04/Assemble other captured scene assets")]
        public static void BuildOtherScenes(){
            if(!EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo())return;
            var index=NativeSceneIndex.Load();PrepareFolder();
            // Keep very large world chunks separate; never preload the entire capture at initial garage startup.
            foreach(string file in index.scenes[0].assets){
                if(file=="OriginalResidenceRuntime.glb")continue;
                string path=Folder+"/World_"+Path.GetFileNameWithoutExtension(file)+".unity";
                if(File.Exists(path))throw new InvalidOperationException("Existing scene preserved "+path);
                var scene=EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Single);NativePrefab(file);
                if(file=="OriginalMainRemainder.glb"){Lights(index.scenes[0],Vector3.zero,"Main");Fog(index.scenes[0]);}
                if(!EditorSceneManager.SaveScene(scene,path))throw new IOException(path);
            }
            foreach(int i in new[]{1,2,3}){
                var row=index.scenes[i];string path=Folder+"/"+row.label+".unity";if(File.Exists(path))throw new InvalidOperationException("Existing scene preserved "+path);
                var scene=EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Single);
                foreach(string file in row.assets)NativePrefab(file);
                Lights(row,Vector3.zero,row.label);Fog(row);
                if(!EditorSceneManager.SaveScene(scene,path))throw new IOException(path);
            }
            AssetDatabase.SaveAssets();
        }
    }
}
