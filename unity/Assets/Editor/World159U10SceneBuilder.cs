using System;
using System.IO;
using System.Linq;
using System.Security.Cryptography;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using World159.U04;
using World159.U10;
namespace World159.Editor {
    public static class World159U10SceneBuilder {
        const string Folder="Assets/Scenes/U10",Previous="Assets/Scenes/U09/NativeMarine.unity",B4="Assets/Scenes/U04/GarageB4.unity",Models="Assets/Models/World159/U10/Fleet",ResourcesFolder="Assets/Resources/World159/U10/Fleet";
        static string Hash(string path){using(var h=SHA256.Create())using(var f=File.OpenRead(path))return BitConverter.ToString(h.ComputeHash(f)).Replace("-","").ToLowerInvariant();}
        static void ValidateFile(string path,string hash){if(!File.Exists(path)||Hash(path)!=hash)throw new InvalidDataException("Original fleet asset mismatch: "+path);}
        static Transform Source(GameObject root,string name){var b=root.GetComponent<World159SourceBindings>();return b.entries.Single(x=>x.originalName==name).node;}
        [Serializable] sealed class SourceTexture {public string file,sha256;public int bytes;}
        [Serializable] sealed class TexturePool {public SourceTexture[] sharedTextures;}
        [MenuItem("WORLD159/U10/Assemble original parking and land fleet")]
        public static void Build(){
            if(!EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo())return;
            if(!File.Exists(Previous)||!File.Exists(B4))throw new FileNotFoundException("First assemble U04 through U09, including the original B4 storage scene");
            if(AssetDatabase.IsValidFolder(Folder))throw new InvalidOperationException("U10 exists; archive before rebuilding");
            var f=FleetData.Load();var json=Resources.Load<TextAsset>("World159/U10/fleet");var pool=JsonUtility.FromJson<TexturePool>(json.text);
            if(pool.sharedTextures==null||pool.sharedTextures.Length!=16)throw new InvalidDataException("Original shared texture inventory");
            foreach(var image in pool.sharedTextures)ValidateFile(Models+"/"+image.file,image.sha256);
            foreach(var row in f.cars){
                string path=Models+"/"+row.id+".glb",binding=Path.ChangeExtension(path,".binding.json").Replace('\\','/');ValidateFile(path,row.glbSha);ValidateFile(binding,row.bindingSha);
            }
            if(!AssetDatabase.IsValidFolder(ResourcesFolder))AssetDatabase.CreateFolder("Assets/Resources/World159/U10","Fleet");
            // Create source-validated prefabs, each loadable separately. No fleet prefabs are referenced by the launch scene.
            foreach(var row in f.cars){
                string path=Models+"/"+row.id+".glb",prefab=Path.ChangeExtension(path,".native.prefab").Replace('\\','/');
                if(!AssetDatabase.LoadAssetAtPath<GameObject>(prefab))World159CapturedSubtreeEditor.CreatePrefab(path);
                string dest=ResourcesFolder+"/"+row.id+".prefab";
                var asset=AssetDatabase.LoadAssetAtPath<GameObject>(prefab);var binding=asset?asset.GetComponent<World159SourceBindings>():null;
                if(!binding||binding.entries.Length!=row.nodeCount)throw new InvalidDataException("Original fleet prefab mismatch "+row.id);
                if(!AssetDatabase.LoadAssetAtPath<GameObject>(dest)&&!AssetDatabase.CopyAsset(prefab,dest))throw new IOException("Could not stage "+dest);
                var resource=AssetDatabase.LoadAssetAtPath<GameObject>(dest);if(!resource||resource.GetComponent<World159SourceBindings>().entries.Length!=row.nodeCount)throw new InvalidDataException("Resource prefab mismatch "+row.id);
            }
            var scene=EditorSceneManager.OpenScene(Previous);var player=scene.GetRootGameObjects().Select(x=>x.GetComponent<World159U04GaragePlayer>()).FirstOrDefault(x=>x);
            if(!player||!player.driver||!player.driver.morph||!player.marine||!player.carRoot)throw new InvalidDataException("U09 assembly unavailable");
            var actual=player.carRoot;var root=new GameObject("Original vehicle fleet - shared native transport root");root.transform.SetPositionAndRotation(actual.transform.position,actual.transform.rotation);
            actual.transform.SetParent(root.transform,false);actual.transform.localPosition=Vector3.zero;actual.transform.localRotation=Quaternion.identity;
            var controller=player.gameObject.AddComponent<World159U10Fleet>();controller.player=player;controller.driver=player.driver;controller.nexus=actual;
            controller.shuttle=Source(player.garageRoot,"Grating lift and shuttle");controller.cradle=Source(player.garageRoot,"Suspended elevator cradle / stays in shaft");
            controller.topGallery=Source(player.garageRoot,"B1 open residential collection");controller.receivingDeck=Source(player.garageRoot,"B1 receiving deck");
            player.carRoot=root;player.parking=controller;player.driver.car=root;player.driver.fleet=controller;
            AssetDatabase.CreateFolder("Assets/Scenes","U10");string path2=Folder+"/NativeFleet.unity";if(!EditorSceneManager.SaveScene(scene,path2,false))throw new IOException("U10 save failed");
            var scenes=EditorBuildSettings.scenes.Where(x=>x.path!=Previous&&x.path!=path2&&x.path!=B4).ToList();
            EditorBuildSettings.scenes=new[]{new EditorBuildSettingsScene(path2,true)}.Concat(scenes).Concat(new[]{new EditorBuildSettingsScene(B4,true)}).ToArray();
            AssetDatabase.SaveAssets();
            Debug.Log("U10_ASSEMBLY: 27 original land model assets (26 original parking IDs), B1 display arrangement, B2-B4 source storage and original 20-second pose timeline. Unity Play Mode and hardware validation required.");
        }
    }
}
