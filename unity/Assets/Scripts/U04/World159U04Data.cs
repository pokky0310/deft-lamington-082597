using System;
using UnityEngine;
namespace World159.U04 {
    [Serializable] public sealed class MechanicsData {
        [Serializable] public sealed class Stats { public int surfaces,basementSteps,walls,dynamic; }
        [Serializable] public sealed class BoundsRow { public float[] min,max; }
        [Serializable] public sealed class ColliderRow { public string name; public BoundsRow bounds; public int meshIndex; public float[] matrix; }
        [Serializable] public sealed class MeshRow { public int vertexCount,indexCount; public string positionF32,indicesU32; }
        [Serializable] public sealed class LiftPart { public string name; public float initialLocalZ; public float[] position,worldPosition; }
        [Serializable] public sealed class LiftRow { public string phase; public float level,heading; public LiftPart[] parts; }
        public string schema,baseline,sourceArtifactSha256,sourceMechanicsSha256;
        public Stats stats; public float[] houseMatrix,spawn,carPosition,carQuaternion,garageOrigin,cameraPosition,cameraQuaternion;
        public float cameraFov,cameraNear,cameraFar;
        public LiftRow lift; public ColliderRow[] surfaces,walls,dynamic; public MeshRow[] meshes;
        public Vector3 Spawn=>Mirror(spawn); public Vector3 GarageOrigin=>Mirror(garageOrigin); public Vector3 CarSpawn=>Mirror(carPosition);
        public Quaternion CarRotation=>new Quaternion(-carQuaternion[0],-carQuaternion[1],carQuaternion[2],carQuaternion[3]);
        public static Vector3 Mirror(float[] a)=>new Vector3(a[0],a[1],-a[2]);
        public static Vector3 Raw(float[] a)=>new Vector3(a[0],a[1],a[2]);
        public static Matrix4x4 Matrix(float[] a) {
            if(a==null||a.Length!=16)throw new InvalidOperationException("Invalid original matrix");
            Matrix4x4 m=new Matrix4x4();for(int i=0;i<16;i++)m[i]=a[i];return m;
        }
        public static MechanicsData Load(){
            var asset=Resources.Load<TextAsset>("World159/U04/mechanics");
            if(asset==null)throw new InvalidOperationException("U04 original mechanics asset not staged");
            var p=JsonUtility.FromJson<MechanicsData>(asset.text);
            if(p==null||p.schema!="W159_ORIGINAL_MECHANICS_1"||p.stats.surfaces!=78||p.stats.walls!=534||p.stats.dynamic!=10||p.surfaces.Length!=78||p.walls.Length!=534||p.dynamic.Length!=10||p.meshes.Length!=234)
                throw new InvalidOperationException("U04 source mechanics inventory mismatch");
            return p;
        }
    }
    [Serializable] public sealed class NativeSceneIndex {
        [Serializable] public sealed class Lamp {
            public string uuid,name,type,parent;
            public Vector3 position,color,target,groundColor;
            public float intensity,distance,angle,penumbra;
            public bool visible;
        }
        [Serializable] public sealed class SceneRow {
            public string label,root;
            public Vector3 background,fogColor;
            public bool hasFog;public float fogDensity;
            public Lamp[] lighting;public string[] assets;
        }
        public string schema,baseline,carAsset,startupCarAsset,startupGarageAsset;public int capturedNodes,representedNodes,sceneCount,startupCarNodes,startupGarageNodes;
        [Serializable] public sealed class DeckAsset { public string filename,sourceRoot;public int nodes,level; }
        public SceneRow[] scenes;public DeckAsset[] deferredDeckAssets;
        public static NativeSceneIndex Load(){
            var a=Resources.Load<TextAsset>("World159/U04/native-scene-index");
            if(a==null)throw new InvalidOperationException("Original scene index not staged");
            var r=JsonUtility.FromJson<NativeSceneIndex>(a.text);
            if(r==null||r.schema!="W159_NATIVE_SCENE_INDEX_1"||r.sceneCount!=5||r.representedNodes!=29298||r.capturedNodes!=29298)
                throw new InvalidOperationException("Source scene index inventory mismatch");
            return r;
        }
    }
}
