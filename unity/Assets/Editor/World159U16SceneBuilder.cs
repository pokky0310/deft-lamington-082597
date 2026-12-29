using System;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using World159.U16;
namespace World159.Editor {
    public static class World159U16SceneBuilder {
        [MenuItem("WORLD159/U16/Assemble original startup slideshow")]
        public static void Build(){
            if(!EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo())return;
            if(!File.Exists(World159Boot.GamePath))throw new FileNotFoundException("Assemble U13 first");
            if(File.Exists(World159Boot.BootPath)||AssetDatabase.IsValidFolder("Assets/Scenes/U16"))throw new InvalidOperationException("Archive existing U16 scene first");
            var scenes=EditorBuildSettings.scenes;
            if(scenes.Count(x=>x.path==World159Boot.GamePath&&x.enabled)!=1)throw new InvalidOperationException("U13 native game scene must be enabled exactly once");
            var history=Resources.Load<TextAsset>("World159/U15/History/history");
            if(!history||!JsonUtility.FromJson<World159.U15.HistoryCatalog>(history.text).Valid())throw new InvalidDataException("Original history assets unavailable");
            AssetDatabase.CreateFolder("Assets/Scenes","U16");
            var scene=EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Single);
            var root=new GameObject("WORLD159 original startup");
            var boot=root.AddComponent<World159Boot>();var view=root.AddComponent<Camera>();
            view.clearFlags=CameraClearFlags.SolidColor;view.backgroundColor=new Color(.025f,.055f,.074f);
            view.cullingMask=0;view.depth=-100;view.allowHDR=false;view.allowMSAA=false;boot.startupCamera=view;
            if(!EditorSceneManager.SaveScene(scene,World159Boot.BootPath,false))throw new IOException("U16 startup save failed");
            EditorBuildSettings.scenes=new[]{new EditorBuildSettingsScene(World159Boot.BootPath,true)}.Concat(scenes).ToArray();
            AssetDatabase.SaveAssets();Debug.Log("U16 startup scene staged; game remains original U13 derivative with later script migrations. Actual Unity runtime verification still required.");
        }
    }
}
