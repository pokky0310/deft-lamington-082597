using System;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using World159.U04;
using World159.U07;
namespace World159.Editor {
    public static class World159U07SceneBuilder {
        const string Folder="Assets/Scenes/U07",Previous="Assets/Scenes/U06/NativeTraffic.unity",Model="Assets/Models/World159/Captured/OriginalNexusMorph.glb";
        [MenuItem("WORLD159/U07/Assemble original NEXUS transformation")]
        public static void Build(){
            if(!EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo())return;
            if(!File.Exists(Previous))throw new FileNotFoundException("First assemble U06",Previous);
            if(AssetDatabase.IsValidFolder(Folder))throw new InvalidOperationException("U07 already exists; archive before rebuilding");
            if(!File.Exists(Model))throw new FileNotFoundException("Original full NEXUS asset missing",Model);
            var rigData=Resources.Load<TextAsset>("World159/U07/nexus-rig");var water=Resources.Load<TextAsset>("World159/U07/water-grid");
            if(!rigData||!water)throw new InvalidOperationException("Original NEXUS source data missing");
            var config=JsonUtility.FromJson<RigData>(rigData.text);var grid=new World159WaterGrid(water.bytes);
            if(config.nodeCount!=176||config.nodes.Length!=35||grid.WetSamples!=22586)throw new InvalidDataException("Source inventory mismatch");
            string prefabPath=Path.ChangeExtension(Model,".native.prefab").Replace('\\','/');
            if(!AssetDatabase.LoadAssetAtPath<GameObject>(prefabPath))World159CapturedSubtreeEditor.CreatePrefab(Model);
            var prefab=AssetDatabase.LoadAssetAtPath<GameObject>(prefabPath);if(!prefab)throw new InvalidDataException("Original NEXUS prefab unavailable");
            var scene=EditorSceneManager.OpenScene(Previous);
            var player=scene.GetRootGameObjects().Select(g=>g.GetComponent<World159U04GaragePlayer>()).FirstOrDefault(p=>p);
            if(!player||!player.driver||!player.driver.traffic||!player.carRoot)throw new InvalidDataException("U06 native controller unavailable");
            var old=player.carRoot;var car=(GameObject)PrefabUtility.InstantiatePrefab(prefab);car.name="Original full NEXUS-01";
            var binding=car.GetComponent<World159SourceBindings>();if(!binding||binding.entries.Length!=config.nodeCount||binding.sourceRoot!=config.sourceRoot)throw new InvalidDataException("NEXUS source binding mismatch");
            foreach(var row in config.nodes)if(!binding.TryGetSourceTransform(row.uuid,out _))throw new InvalidDataException("Missing NEXUS node "+row.role);
            car.transform.SetPositionAndRotation(old.transform.position,old.transform.rotation);car.transform.localScale=old.transform.localScale;
            var rig=car.AddComponent<World159U07Rig>();var vehicle=player.gameObject.AddComponent<World159U07Vehicle>();vehicle.rig=rig;
            player.carRoot=car;player.driver.morph=vehicle;player.driver.car=car;UnityEngine.Object.DestroyImmediate(old);
            AssetDatabase.CreateFolder("Assets/Scenes","U07");string path=Folder+"/NativeNexus.unity";
            if(!EditorSceneManager.SaveScene(scene,path,false))throw new IOException("U07 scene save failed");
            EditorBuildSettings.scenes=new[]{new EditorBuildSettingsScene(path,true)}.Concat(EditorBuildSettings.scenes.Where(x=>x.path!=Previous&&x.path!=path)).ToArray();
            AssetDatabase.SaveAssets();
            Debug.Log("U07_ASSEMBLY: complete 176-node original NEXUS rig, source water query grid, original U06 exterior scenes; Unity Play Mode and device QA still required.");
        }
    }
}
