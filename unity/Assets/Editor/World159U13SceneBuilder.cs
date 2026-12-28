using System;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using World159.U04;
using World159.U13;
namespace World159.Editor {
 public static class World159U13SceneBuilder {
    const string Previous="Assets/Scenes/U12/NativeSettings.unity",Folder="Assets/Scenes/U13",Output=Folder+"/NativeEnvironment.unity";
    [MenuItem("WORLD159/U13/Assemble environment and NEO time attack")]
    public static void Build(){
        if(!EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo())return;
        if(!File.Exists(Previous))throw new FileNotFoundException("Assemble U12 first");
        if(File.Exists(Output)||AssetDatabase.IsValidFolder(Folder))throw new InvalidOperationException("Archive previous U13 assembly first");
        var scene=EditorSceneManager.OpenScene(Previous);
        var player=scene.GetRootGameObjects().Select(x=>x.GetComponent<World159U04GaragePlayer>()).FirstOrDefault(x=>x);
        if(!player||!player.driver||!player.marine||!player.settings||!player.parking||!player.activities)throw new InvalidDataException("U12 assembly incomplete");
        var regions=Resources.Load<TextAsset>("World159/U13/regions");
        var shader=Resources.Load<Shader>("World159/U13/Environment");
        if(!regions||!shader)throw new InvalidDataException("U13 assets missing");
        new EnvironmentClock(JsonUtility.FromJson<SourceRegions>(regions.text));
        var env=player.gameObject.AddComponent<World159U13Environment>();env.player=player;var audioRoot=new GameObject("U13 original vehicle and weather effects");audioRoot.transform.SetParent(player.transform,false);env.audio=audioRoot.AddComponent<World159U13Audio>();player.settings.environment=env;
        AssetDatabase.CreateFolder("Assets/Scenes","U13");
        if(!EditorSceneManager.SaveScene(scene,Output,false))throw new IOException("U13 scene save failed");
        var scenes=EditorBuildSettings.scenes.Where(x=>x.path!=Previous&&x.path!=Output).ToArray();
        EditorBuildSettings.scenes=new[]{new EditorBuildSettingsScene(Output,true)}.Concat(scenes).ToArray();
        AssetDatabase.SaveAssets();Debug.Log("U13 environment and NEO time attack staged. Unity/device parity remains unverified.");
    }
 }
}
