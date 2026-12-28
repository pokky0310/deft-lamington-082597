using System;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using World159.U04;
using World159.U06;
namespace World159.Editor {
    public static class World159U06SceneBuilder {
        const string Folder="Assets/Scenes/U06",Previous="Assets/Scenes/U05/NativeDrive.unity";
        static readonly int[] SourceColors={14307657,6990282,15843661,12965343,4613006,10136207,3100775,2106923};
        [MenuItem("WORLD159/U06/Assemble original traffic and navigation")]
        public static void Build(){
            if(!EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo())return;
            if(!File.Exists(Previous))throw new FileNotFoundException("First assemble U05",Previous);
            if(AssetDatabase.IsValidFolder(Folder))throw new InvalidOperationException("U06 exists; archive before regenerating.");
            var input=Resources.Load<TextAsset>("World159/U06/traffic");if(!input)throw new InvalidDataException("U06 traffic capture missing");
            var d=JsonUtility.FromJson<TrafficData>(input.text);TrafficSimulation.Validate(d);
            AssetDatabase.CreateFolder("Assets/Scenes","U06");
            var primitive=GameObject.CreatePrimitive(PrimitiveType.Cube);var mesh=UnityEngine.Object.Instantiate(primitive.GetComponent<MeshFilter>().sharedMesh);UnityEngine.Object.DestroyImmediate(primitive);
            AssetDatabase.CreateAsset(mesh,Folder+"/OriginalTrafficBox.asset");
            var shader=Shader.Find("Universal Render Pipeline/Lit");if(!shader)shader=Shader.Find("Standard");if(!shader)throw new InvalidOperationException("Lit shader unavailable");
            var materials=new Material[8];for(int i=0;i<materials.Length;i++){int n=SourceColors[i];var color=new Color32((byte)(n>>16),(byte)(n>>8),(byte)n,255);var m=new Material(shader){enableInstancing=true,color=color};if(m.HasProperty("_Smoothness"))m.SetFloat("_Smoothness",i==7?.1f:.35f);AssetDatabase.CreateAsset(m,Folder+"/TrafficMaterial"+i+".mat");materials[i]=m;}
            var scene=EditorSceneManager.OpenScene(Previous);var player=scene.GetRootGameObjects().Select(g=>g.GetComponent<World159U04GaragePlayer>()).FirstOrDefault(x=>x);
            if(!player||!player.driver)throw new InvalidDataException("U05 native driver unavailable");
            var traffic=player.gameObject.AddComponent<World159U06Traffic>();traffic.player=player;traffic.driver=player.driver;traffic.box=mesh;traffic.materials=materials;traffic.count=d.activeCount;player.driver.traffic=traffic;
            string path=Folder+"/NativeTraffic.unity";if(!EditorSceneManager.SaveScene(scene,path,false))throw new IOException("U06 save failed");
            EditorBuildSettings.scenes=new[]{new EditorBuildSettingsScene(path,true)}.Concat(EditorBuildSettings.scenes.Where(s=>s.path!=Previous&&s.path!=path)).ToArray();AssetDatabase.SaveAssets();
            Debug.Log($"U06_ASSEMBLY: {d.routes.Length} source routes, {d.signals.Length} signals, {d.cars.Length} source vehicle spawn slots; {d.addedWestStops} corrected stop bindings. Device and editor verification still required.");
        }
    }
}
