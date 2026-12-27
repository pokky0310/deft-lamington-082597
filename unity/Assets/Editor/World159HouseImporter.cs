using System;
using System.IO;
using UnityEditor;
using UnityEditor.AssetImporters;
using UnityEngine;
using UnityEngine.Rendering;

namespace World159.Editor {
    // Editor-time import: creates native meshes and collider assets. No runtime GLTF loading or shader reconstruction.
    [ScriptedImporter(2,"w159house")]
    public sealed class World159HouseImporter : ScriptedImporter {
        const string ShaderPath="Assets/Shaders/World159MobileUnlit.shader";
        public override void OnImportAsset(AssetImportContext ctx) {
            World159Data.House source;
            using (var input=File.OpenRead(ctx.assetPath)) source=World159Data.ReadHouse(input);
            var shader=AssetDatabase.LoadAssetAtPath<Shader>(ShaderPath);
            if(shader==null) throw new InvalidDataException("Missing mobile vertex shader");
            ctx.DependsOnSourceAsset(ShaderPath);
            var opaque=new Material(shader){name="House baked opaque",renderQueue=(int)RenderQueue.Geometry};
            var glass=new Material(shader){name="House baked glass",renderQueue=(int)RenderQueue.Transparent};
            opaque.SetFloat("_VertexColor",1);glass.SetFloat("_VertexColor",1);glass.SetFloat("_SrcBlend",(float)BlendMode.SrcAlpha);glass.SetFloat("_DstBlend",(float)BlendMode.OneMinusSrcAlpha);glass.SetFloat("_ZWrite",0);glass.SetOverrideTag("RenderType","Transparent");
            ctx.AddObjectToAsset("opaque",opaque);ctx.AddObjectToAsset("glass",glass);
            var root=new GameObject("WORLD159 residence - U02");
            var renderRoot=new GameObject("Render batches");renderRoot.transform.SetParent(root.transform,false);
            var physicsRoot=new GameObject("Collision proxies");physicsRoot.transform.SetParent(root.transform,false);
            var filters=new MeshFilter[source.Batches.Length];var lodMeshes=new Mesh[source.Batches.Length];
            for(int i=0;i<source.Batches.Length;i++) {
                var b=source.Batches[i];var mesh=CreateMesh(b.Name,b.Positions,b.Indices,b.Colors);ctx.AddObjectToAsset("render_mesh_"+i,mesh);
                var child=new GameObject(b.Name);child.transform.SetParent(renderRoot.transform,false);child.transform.localPosition=V(b.Origin);
                filters[i]=child.AddComponent<MeshFilter>();filters[i].sharedMesh=mesh;var renderer=child.AddComponent<MeshRenderer>();renderer.sharedMaterial=b.Material==0?opaque:glass;renderer.shadowCastingMode=ShadowCastingMode.Off;renderer.receiveShadows=false;renderer.lightProbeUsage=LightProbeUsage.Off;renderer.reflectionProbeUsage=ReflectionProbeUsage.Off;renderer.motionVectorGenerationMode=MotionVectorGenerationMode.ForceNoMotion;
                if(b.Far!=null){var lod=CreateMesh(b.Far.Name,b.Far.Positions,b.Far.Indices,b.Far.Colors);ctx.AddObjectToAsset("far_mesh_"+i,lod);lodMeshes[i]=lod;}
            }
            for(int i=0;i<source.Collisions.Length;i++) {
                var c=source.Collisions[i];var mesh=CreateMesh(c.Name,c.Positions,c.Indices,null);ctx.AddObjectToAsset("collision_mesh_"+i,mesh);
                var child=new GameObject(c.Name);child.transform.SetParent(physicsRoot.transform,false);var collider=child.AddComponent<MeshCollider>();collider.sharedMesh=mesh;collider.convex=false;
            }
            foreach(var b in source.Boxes){var child=new GameObject(b.Name);child.transform.SetParent(physicsRoot.transform,false);var min=V(b.Min);var max=V(b.Max);var box=child.AddComponent<BoxCollider>();box.center=(min+max)*.5f;var size=max-min;box.size=new Vector3(Mathf.Max(.025f,size.x),Mathf.Max(.025f,size.y),Mathf.Max(.025f,size.z));}
            root.AddComponent<World159HouseLod>().Configure(filters,lodMeshes);
            ctx.AddObjectToAsset("root",root);ctx.SetMainObject(root);
        }
        static Vector3 V(float[] a){return new Vector3(a[0],a[1],a[2]);}
        static Mesh CreateMesh(string name,float[] positions,int[] indices,byte[] rgba){
            int n=positions.Length/3;var mesh=new Mesh{name=name,indexFormat=n>65535?IndexFormat.UInt32:IndexFormat.UInt16};var points=new Vector3[n];for(int i=0;i<n;i++)points[i]=new Vector3(positions[3*i],positions[3*i+1],positions[3*i+2]);mesh.vertices=points;
            if(rgba!=null){var c=new Color32[n];for(int i=0;i<n;i++)c[i]=new Color32(rgba[4*i],rgba[4*i+1],rgba[4*i+2],rgba[4*i+3]);mesh.colors32=c;}
            mesh.SetTriangles(indices,0,true);mesh.RecalculateBounds();return mesh;
        }
    }
}
