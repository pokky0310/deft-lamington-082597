using System;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using World159.U04;
using World159.U08;
namespace World159.Editor {
    public static class World159U08SceneBuilder {
        const string Folder="Assets/Scenes/U08",Previous="Assets/Scenes/U07/NativeNexus.unity";
        [MenuItem("WORLD159/U08/Assemble original activities and air-sea traffic")]
        public static void Build(){
            if(!EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo())return;
            if(!File.Exists(Previous))throw new FileNotFoundException("First assemble U07",Previous);
            if(AssetDatabase.IsValidFolder(Folder))throw new InvalidOperationException("U08 exists; archive before rebuilding");
            var a=Resources.Load<TextAsset>("World159/U08/activities");var m=Resources.Load<TextAsset>("World159/U08/vehicle-meshes");
            if(!a||!m)throw new InvalidDataException("Original U08 capture missing");
            var data=JsonUtility.FromJson<ActivityData>(a.text);data.Validate();var src=JsonUtility.FromJson<SourceVehicleMeshes>(m.text);
            if(src.schema!="W159_U08_SOURCE_MESH_1"||src.meshes.Length!=6)throw new InvalidDataException("Original dynamic mesh inventory mismatch");
            var scene=EditorSceneManager.OpenScene(Previous);var player=scene.GetRootGameObjects().Select(x=>x.GetComponent<World159U04GaragePlayer>()).FirstOrDefault(x=>x);
            if(!player||!player.driver||!player.driver.morph||!player.driver.traffic)throw new InvalidDataException("U07 scene assembly unavailable");
            var shader=Shader.Find("Universal Render Pipeline/Lit");if(!shader)shader=Shader.Find("Standard");if(!shader)throw new InvalidOperationException("Lit shader unavailable");AssetDatabase.CreateFolder("Assets/Scenes","U08");
            var meshes=new Mesh[6];var materials=new Material[6];int vCount=0,tCount=0;
            for(int i=0;i<6;i++){var r=src.meshes[i];int n=r.positions.Length/3;if(r.normals.Length!=n*3||r.uv.Length!=n*2||r.indices.Length%3!=0)throw new InvalidDataException("Invalid original mesh buffer "+r.role);
                var v=new Vector3[n];var normal=new Vector3[n];var uv=new Vector2[n];int[] idx=(int[])r.indices.Clone();
                for(int j=0;j<n;j++){v[j]=new Vector3(r.positions[j*3],r.positions[j*3+1],-r.positions[j*3+2]);normal[j]=new Vector3(r.normals[j*3],r.normals[j*3+1],-r.normals[j*3+2]);uv[j]=new Vector2(r.uv[j*2],r.uv[j*2+1]);}
                for(int j=0;j<idx.Length;j+=3){int t=idx[j+1];idx[j+1]=idx[j+2];idx[j+2]=t;}var mesh=new Mesh{name="Original "+r.role};mesh.vertices=v;mesh.normals=normal;mesh.uv=uv;mesh.triangles=idx;mesh.RecalculateBounds();AssetDatabase.CreateAsset(mesh,Folder+"/"+r.role+".asset");meshes[i]=mesh;vCount+=n;tCount+=idx.Length/3;
                var color=new Color(r.color[0],r.color[1],r.color[2],1).gamma;var mat=Material(shader,color,1-r.roughness,r.metalness);AssetDatabase.CreateAsset(mat,Folder+"/"+r.role+".mat");materials[i]=mat;
            }
            var police=Material(shader,new Color32(32,112,188,255),.35f,0);int rgb=2126012;police.color=new Color32((byte)(rgb>>16),(byte)(rgb>>8),(byte)rgb,255);AssetDatabase.CreateAsset(police,Folder+"/OriginalPolice.mat");player.driver.traffic.policeMaterial=police;
            var activities=player.gameObject.AddComponent<World159U08Activities>();activities.player=player;activities.driver=player.driver;activities.traffic=player.driver.traffic;activities.meshes=meshes;activities.materials=materials;player.activities=activities;
            string path=Folder+"/NativeActivities.unity";if(!EditorSceneManager.SaveScene(scene,path,false))throw new IOException("U08 save failed");
            EditorBuildSettings.scenes=new[]{new EditorBuildSettingsScene(path,true)}.Concat(EditorBuildSettings.scenes.Where(x=>x.path!=Previous&&x.path!=path)).ToArray();AssetDatabase.SaveAssets();
            Debug.Log($"U08_ASSEMBLY: 9 source activities, 6 ship routes, 2 runways, {vCount} original vertices / {tCount} triangles. Unity Play Mode and hardware QA required.");
        }
        static Material Material(Shader s,Color c,float smooth,float metallic){var m=new Material(s){enableInstancing=true,color=c};if(m.HasProperty("_Smoothness"))m.SetFloat("_Smoothness",smooth);if(m.HasProperty("_Metallic"))m.SetFloat("_Metallic",metallic);return m;}
    }
}
