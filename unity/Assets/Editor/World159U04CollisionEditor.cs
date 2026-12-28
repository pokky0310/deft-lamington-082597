using System;
using System.IO;
using UnityEditor;
using UnityEngine;
using UnityEngine.Rendering;
using World159.U04;
namespace World159.Editor {
    // Geometry of the original browser's actual collision proxies, not visual-mesh guesses.
    public static class World159U04CollisionEditor {
        public const int FloorLayer=28,WallLayer=29;
        const string Folder="Assets/Models/World159/U04Physics";
        static void ConfigureLayers(){
            var tags=AssetDatabase.LoadAllAssetsAtPath("ProjectSettings/TagManager.asset");
            if(tags.Length==0)throw new InvalidOperationException("TagManager unavailable");
            var so=new SerializedObject(tags[0]);var layers=so.FindProperty("layers");
            foreach(var pair in new[]{(FloorLayer,"W159WalkSurface"),(WallLayer,"W159Obstacle")}){
                var prop=layers.GetArrayElementAtIndex(pair.Item1);
                if(prop.stringValue!=""&&prop.stringValue!=pair.Item2)throw new InvalidOperationException("Collision layer occupied: "+pair.Item1);
                prop.stringValue=pair.Item2;
            }
            so.ApplyModifiedProperties();
        }
        public static GameObject Create(MechanicsData source) {
            ConfigureLayers();
            if(AssetDatabase.IsValidFolder(Folder))throw new InvalidOperationException("Preserve prior collision asset folder; explicit clean rebuild required.");
            AssetDatabase.CreateFolder("Assets/Models/World159","U04Physics");
            var root=new GameObject("U04 original residence collision proxies");
            Matrix4x4 house=MechanicsData.Matrix(source.houseMatrix);
            Vector3 origin=MechanicsData.Mirror(new[]{house[12],house[13],house[14]});
            root.transform.position=origin;
            int meshCount=0,boxes=0;
            try {
                void Add(MechanicsData.ColliderRow row,int layer,int number,string category){
                    GameObject obj=new GameObject(category+"_"+number+"_"+row.name);obj.transform.SetParent(root.transform,false);obj.layer=layer;
                    if(row.meshIndex>=0){
                        var data=source.meshes[row.meshIndex];var raw=Convert.FromBase64String(data.positionF32);var rawIndex=Convert.FromBase64String(data.indicesU32);
                        if(raw.Length!=data.vertexCount*12||rawIndex.Length!=data.indexCount*4||data.indexCount%3!=0)throw new InvalidDataException("Source collision byte mismatch");
                        float[] p=new float[data.vertexCount*3];int[] ix=new int[data.indexCount];Buffer.BlockCopy(raw,0,p,0,raw.Length);Buffer.BlockCopy(rawIndex,0,ix,0,rawIndex.Length);
                        Matrix4x4 m=house*MechanicsData.Matrix(row.matrix);var v=new Vector3[data.vertexCount];
                        for(int j=0;j<v.Length;j++){Vector3 z=m.MultiplyPoint3x4(new Vector3(p[3*j],p[3*j+1],p[3*j+2]));v[j]=new Vector3(z.x,z.y,-z.z)-origin;}
                        // Reflection reverses the original winding; restore source-facing normals.
                        bool flip=m.determinant>=0;for(int j=0;j<ix.Length;j+=3){if(ix[j]<0||ix[j+1]<0||ix[j+2]<0||ix[j]>=v.Length||ix[j+1]>=v.Length||ix[j+2]>=v.Length)throw new InvalidDataException("Source collision index invalid");if(flip){int t=ix[j+1];ix[j+1]=ix[j+2];ix[j+2]=t;}}
                        var mesh=new Mesh{name=category+"_"+number,indexFormat=v.Length>65535?IndexFormat.UInt32:IndexFormat.UInt16};mesh.vertices=v;mesh.SetTriangles(ix,0);mesh.RecalculateBounds();
                        AssetDatabase.CreateAsset(mesh,Folder+"/"+category+"_"+number+".asset");var collider=obj.AddComponent<MeshCollider>();collider.sharedMesh=mesh;meshCount++;
                    }else{
                        // Original house-local axis-aligned boxes transformed by the original house matrix.
                        Vector3 mn=MechanicsData.Raw(row.bounds.min),mx=MechanicsData.Raw(row.bounds.max),lo=new Vector3(float.PositiveInfinity,float.PositiveInfinity,float.PositiveInfinity),hi=-lo;
                        for(int n=0;n<8;n++){Vector3 v=house.MultiplyPoint3x4(new Vector3((n&1)==0?mn.x:mx.x,(n&2)==0?mn.y:mx.y,(n&4)==0?mn.z:mx.z));v=new Vector3(v.x,v.y,-v.z)-origin;lo=Vector3.Min(lo,v);hi=Vector3.Max(hi,v);}
                        var c=obj.AddComponent<BoxCollider>();c.center=(lo+hi)*.5f;c.size=hi-lo;boxes++;
                    }
                }
                for(int i=0;i<source.surfaces.Length;i++)Add(source.surfaces[i],FloorLayer,i,"walk");
                for(int i=0;i<source.walls.Length;i++)Add(source.walls[i],WallLayer,i,"wall");
                // Doors are the exact captured initial boxes; motion binding is a separate parity task.
                for(int i=0;i<source.dynamic.Length;i++)Add(source.dynamic[i],WallLayer,i,"doorInitial");
                if(meshCount+boxes!=622)throw new InvalidDataException("Source collider count mismatch");
                Debug.Log($"U04_COLLIDERS_CREATED {meshCount} source mesh proxies and {boxes} source boxes; Unity runtime tests still required.");
                return root;
            } catch {UnityEngine.Object.DestroyImmediate(root);throw;}
        }
    }
}
