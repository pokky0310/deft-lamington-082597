using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.SceneManagement;
using World159.U04;
using World159.U05;
namespace World159.Editor {
    // Add U05 without replacing U04 scenes. Requires U04 staging and U05 generated world source index.
    public static class World159U05SceneBuilder {
        const string Folder="Assets/Scenes/U05",Old="Assets/Scenes/U04",Models="Assets/Models/World159/Captured";
        static void Layer(int index,string name){
            var tags=AssetDatabase.LoadAllAssetsAtPath("ProjectSettings/TagManager.asset");var so=new SerializedObject(tags[0]);
            var p=so.FindProperty("layers").GetArrayElementAtIndex(index);if(p.stringValue!=""&&p.stringValue!=name)throw new InvalidOperationException("Owned layer slot conflict "+index);p.stringValue=name;so.ApplyModifiedProperties();
        }
        static GameObject Import(string file){
            string glb=Models+"/"+file,p=Path.ChangeExtension(glb,".native.prefab").Replace('\\','/');
            if(!File.Exists(glb))throw new FileNotFoundException("Stage original GLB first",glb);
            if(!AssetDatabase.LoadAssetAtPath<GameObject>(p))World159CapturedSubtreeEditor.CreatePrefab(glb);
            var asset=AssetDatabase.LoadAssetAtPath<GameObject>(p);if(!asset)throw new InvalidDataException("Source prefab unavailable "+p);
            return (GameObject)PrefabUtility.InstantiatePrefab(asset);
        }
        static int Surface(Transform node,Transform root){
            int count=0;
            // Bind actual imported meshes; layer only those original surface render nodes.
            foreach(var mf in node.GetComponentsInChildren<MeshFilter>(true)){
                if(mf.sharedMesh==null||mf.GetComponent<Renderer>()==null)continue;
                var old=mf.GetComponent<MeshCollider>();if(!old){old=mf.gameObject.AddComponent<MeshCollider>();old.sharedMesh=mf.sharedMesh;}
                mf.gameObject.layer=World159U05World.RoadLayer;count++;
            }
            if(count==0)throw new InvalidDataException("Original surface mesh missing "+node.name);
            return count;
        }
        static void SourceSurface(GameObject root,string uid){
            var b=root.GetComponent<World159SourceBindings>();if(!b.TryGetSourceTransform(uid,out var node))throw new InvalidDataException("Original road UUID unavailable "+uid);
            Surface(node,root.transform);
        }
        static int Obstacles(GameObject root,string[] ids){
            // Conservative native AABBs of captured buildings, not the complete JS query-box registry.
            var table=root.GetComponent<World159SourceBindings>();var container=new GameObject("U05 approximate original-building bounds");container.transform.SetParent(root.transform,false);
            int count=0;
            foreach(var uid in ids??Array.Empty<string>()){
                if(!table.TryGetSourceTransform(uid,out var node))throw new InvalidDataException("Original obstacle UUID unavailable "+uid);
                foreach(var rend in node.GetComponentsInChildren<Renderer>(true)){
                    if(!rend.enabled||!rend.gameObject.activeInHierarchy)continue;
                    Bounds b=rend.bounds;Vector3 size=b.size;
                    if(size.y<.52f||size.x<.075f||size.z<.075f)continue;
                    var box=new GameObject("Captured AABB "+uid);box.layer=World159U05World.ObstacleLayer;box.transform.SetParent(container.transform,false);box.transform.position=b.center;
                    var c=box.AddComponent<BoxCollider>();c.size=size;count++;
                }
            }
            return count;
        }
        static void Save(Scene scene,string path){if(!EditorSceneManager.SaveScene(scene,path))throw new IOException(path);}
        [MenuItem("WORLD159/U05/Assemble original land-driving stage")]
        public static void Build(){
            if(!EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo())return;
            if(!File.Exists(Old+"/GarageResidence.unity")||!File.Exists(Old+"/Residence.unity"))throw new InvalidOperationException("First assemble U04 from the original data");
            if(AssetDatabase.IsValidFolder(Folder))throw new InvalidOperationException("Existing U05 scene folder preserved. Explicitly archive it before rebuilding.");
            var world=WorldIndex.Load();Layer(World159U05World.RoadLayer,"W159DriveSurface");Layer(World159U05World.ObstacleLayer,"W159DriveObstacle");
            AssetDatabase.CreateFolder("Assets/Scenes","U05");var settings=new List<EditorBuildSettingsScene>();
            int road=0,terrain=0,obstacles=0;
            foreach(var c in world.chunks){
                var scene=EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Single);var root=Import(c.filename);
                foreach(var uid in c.roadUuids??Array.Empty<string>()){SourceSurface(root,uid);road++;}
                foreach(var uid in c.terrainUuids??Array.Empty<string>()){SourceSurface(root,uid);terrain++;}
                obstacles+=Obstacles(root,c.obstacleUuids);
                string path=Folder+"/"+c.scene+".unity";Save(scene,path);settings.Add(new EditorBuildSettingsScene(path,true));
            }
            if(road!=world.sourceRoadNodes)throw new InvalidDataException("Source road inventory mismatch "+road);
            var residence=EditorSceneManager.OpenScene(Old+"/Residence.unity",OpenSceneMode.Single);
            var anchor=residence.GetRootGameObjects().Select(x=>x.GetComponent<World159U04ResidenceAnchor>()).FirstOrDefault(x=>x);
            if(!anchor||!anchor.geometryRoot)throw new InvalidDataException("Original residence anchor unavailable");
            var table=anchor.geometryRoot.GetComponent<World159SourceBindings>();
            foreach(string name in new[]{"V71_road","V71_entry_walk","V71_garden_walk","V75_exterior_terrace","V68_lift_split_deck"}){
                var row=table.entries.Single(x=>x.originalName==name);Surface(row.node,anchor.geometryRoot.transform);
            }
            string residencePath=Folder+"/ResidenceDrive.unity";
            if(!EditorSceneManager.SaveScene(residence,residencePath,false))throw new IOException("U05 residence derivative save failed");
            var stage=EditorSceneManager.OpenScene(Old+"/GarageResidence.unity",OpenSceneMode.Single);
            var controller=stage.GetRootGameObjects().Select(x=>x.GetComponent<World159U04GaragePlayer>()).FirstOrDefault(x=>x);
            if(!controller)throw new InvalidDataException("Original U04 motor unavailable");
            controller.residenceScene="ResidenceDrive";
            controller.driver=controller.gameObject.AddComponent<World159U05Driving>();controller.driver.world=controller.gameObject.AddComponent<World159U05World>();
            string stagePath=Folder+"/NativeDrive.unity";if(!EditorSceneManager.SaveScene(stage,stagePath,false))throw new IOException("U05 stage save failed");
            var deckScenes=new[]{"GarageB2","GarageB3"}.Select(x=>Old+"/"+x+".unity").Where(File.Exists).Select(x=>new EditorBuildSettingsScene(x,true));
            EditorBuildSettings.scenes=new[]{new EditorBuildSettingsScene(stagePath,true),new EditorBuildSettingsScene(residencePath,true)}.Concat(deckScenes).Concat(settings).ToArray();
            AssetDatabase.SaveAssets();EditorSceneManager.OpenScene(stagePath,OpenSceneMode.Single);
            Debug.Log($"U05_ASSEMBLY: {road} original road nodes, {terrain} captured terrain nodes, {obstacles} approximate building AABBs; Unity Play Mode and physical device QA still required.");
        }
    }
}
