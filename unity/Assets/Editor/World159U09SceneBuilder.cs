using System;
using System.IO;
using System.IO.Compression;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using World159.U04;
using World159.U09;
namespace World159.Editor {
    public static class World159U09SceneBuilder {
        const string Folder="Assets/Scenes/U09",Previous="Assets/Scenes/U08/NativeActivities.unity";
        [MenuItem("WORLD159/U09/Assemble original marine environment")]
        public static void Build(){
            if(!EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo())return;
            if(!File.Exists(Previous))throw new FileNotFoundException("First assemble U08",Previous);
            if(AssetDatabase.IsValidFolder(Folder))throw new InvalidOperationException("U09 exists; archive before rebuilding");
            var c=Resources.Load<TextAsset>("World159/U09/marine-config");var m=Resources.Load<TextAsset>("World159/U09/marine-meshes");
            if(!c||!m)throw new InvalidDataException("Original marine capture missing");
            var data=JsonUtility.FromJson<MarineConfig>(c.text);data.Validate();MarineSourceMeshes src;
            using(var g=new GZipStream(new MemoryStream(m.bytes),CompressionMode.Decompress))using(var r=new StreamReader(g))src=JsonUtility.FromJson<MarineSourceMeshes>(r.ReadToEnd());
            if(src.schema!="W159_MARINE_MESH_1"||src.models.Length!=18||src.batches.Length!=14||src.batches.Sum(x=>x.count)!=120)throw new InvalidDataException("Original marine mesh inventory");
            var scene=EditorSceneManager.OpenScene(Previous);var player=scene.GetRootGameObjects().Select(x=>x.GetComponent<World159U04GaragePlayer>()).FirstOrDefault(x=>x);
            if(!player||!player.driver||!player.driver.morph||!player.activities)throw new InvalidDataException("U08 scene unavailable");
            var shader=Shader.Find("World159/MarineVertex");var particleShader=Shader.Find("World159/MarineParticle");if(!shader||!particleShader)throw new InvalidDataException("U09 shaders unavailable");
            AssetDatabase.CreateFolder("Assets/Scenes","U09");
            var meshes=new Mesh[18];var materials=new Material[18];int vc=0,tc=0;
            for(int i=0;i<18;i++){
                var a=src.models[i];int n=a.positions.Length/3;if(a.normals.Length!=n*3||a.indices.Length%3!=0||(i<12&&a.colors.Length!=n*3))throw new InvalidDataException("Invalid original mesh "+a.role);
                var v=new Vector3[n];var normals=new Vector3[n];var colors=new Color[n];var idx=(int[])a.indices.Clone();
                for(int j=0;j<n;j++){
                    v[j]=new Vector3(a.positions[j*3],a.positions[j*3+1],-a.positions[j*3+2]);normals[j]=new Vector3(a.normals[j*3],a.normals[j*3+1],-a.normals[j*3+2]);
                    var color=i<12?new Color(a.colors[j*3],a.colors[j*3+1],a.colors[j*3+2],1):Color.white;colors[j]=QualitySettings.activeColorSpace==ColorSpace.Linear?color:color.gamma;
                }
                for(int j=0;j<idx.Length;j+=3){int t=idx[j+1];idx[j+1]=idx[j+2];idx[j+2]=t;}
                var mesh=new Mesh{name="Original "+a.role};mesh.vertices=v;mesh.normals=normals;mesh.colors=colors;mesh.triangles=idx;mesh.RecalculateBounds();AssetDatabase.CreateAsset(mesh,Folder+"/"+a.role+".asset");meshes[i]=mesh;vc+=n;tc+=idx.Length/3;
                var mat=new Material(shader){enableInstancing=true,color=LinearColor(a.tint).gamma};mat.SetColor("_EmissionColor",(LinearColor(a.emissive)*a.emissiveIntensity).gamma);mat.SetFloat("_TailMotion",i<12?1:0);AssetDatabase.CreateAsset(mat,Folder+"/"+a.role+".mat");materials[i]=mat;
            }
            var bed=new Material(shader){enableInstancing=true,color=Color.white};AssetDatabase.CreateAsset(bed,Folder+"/Seabed.mat");
            var particle=new Material(particleShader){enableInstancing=true};int rgb=11988195;particle.color=new Color32((byte)(rgb>>16),(byte)(rgb>>8),(byte)rgb,115);AssetDatabase.CreateAsset(particle,Folder+"/Particle.mat");
            var quad=new Mesh{name="Marine billboard"};quad.vertices=new[]{new Vector3(-.5f,-.5f,0),new Vector3(.5f,-.5f,0),new Vector3(.5f,.5f,0),new Vector3(-.5f,.5f,0)};quad.uv=new[]{Vector2.zero,Vector2.right,Vector2.one,Vector2.up};quad.triangles=new[]{0,2,1,0,3,2};quad.RecalculateBounds();AssetDatabase.CreateAsset(quad,Folder+"/Particle.asset");
            var marine=player.gameObject.AddComponent<World159U09Marine>();marine.player=player;marine.driver=player.driver;marine.meshes=meshes;marine.materials=materials;marine.decorBatches=src.batches;marine.bedMaterial=bed;marine.particleMesh=quad;marine.particleMaterial=particle;player.marine=marine;
            string path=Folder+"/NativeMarine.unity";if(!EditorSceneManager.SaveScene(scene,path,false))throw new IOException("U09 save failed");
            EditorBuildSettings.scenes=new[]{new EditorBuildSettingsScene(path,true)}.Concat(EditorBuildSettings.scenes.Where(x=>x.path!=Previous&&x.path!=path)).ToArray();AssetDatabase.SaveAssets();
            Debug.Log($"U09_ASSEMBLY: six original fish species, 120 source instances, {vc} vertices / {tc} triangles. Unity Play Mode and device QA required.");
        }
        static Color LinearColor(float[] rgb)=>new Color(rgb[0],rgb[1],rgb[2],1);
    }
}
