using System;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using World159.U04;
using World159.U12;
namespace World159.Editor {
 public static class World159U12SceneBuilder {
    const string Previous="Assets/Scenes/U10/NativeFleet.unity",Folder="Assets/Scenes/U12",Output=Folder+"/NativeSettings.unity";
    [MenuItem("WORLD159/U12/Assemble original mobile settings and layout")]
    public static void Build(){
        if(!EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo())return;
        if(!File.Exists(Previous))throw new FileNotFoundException("Assemble U10 first");
        if(File.Exists(Output)||AssetDatabase.IsValidFolder(Folder))throw new InvalidOperationException("Archive any previous U12 assembly before rebuilding");
        var source=Resources.Load<TextAsset>("World159/U12/source-settings");if(!source)throw new InvalidDataException("Pinned original settings absent");
        var spec=JsonUtility.FromJson<SourceSettingsCatalog>(source.text);spec.Validate();
        var scene=EditorSceneManager.OpenScene(Previous);
        var player=scene.GetRootGameObjects().Select(x=>x.GetComponent<World159U04GaragePlayer>()).FirstOrDefault(x=>x);
        if(!player||!player.driver||!player.parking||!player.activities||!player.marine)throw new InvalidDataException("U10 assembly incomplete");
        var settings=player.gameObject.AddComponent<World159NativeSettings>();settings.player=player;player.settings=settings;
        AssetDatabase.CreateFolder("Assets/Scenes","U12");
        if(!EditorSceneManager.SaveScene(scene,Output,false))throw new IOException("U12 scene save failed");
        var scenes=EditorBuildSettings.scenes.Where(x=>x.path!=Previous&&x.path!=Output).ToArray();
        EditorBuildSettings.scenes=new[]{new EditorBuildSettingsScene(Output,true)}.Concat(scenes).ToArray();AssetDatabase.SaveAssets();
        Debug.Log("U12 assembly saved; 43 original settings controls are represented, functional native adapters remain subject to original and device verification. Pending source functions deliberately disabled.");
    }
 }
}
