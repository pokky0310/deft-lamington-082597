using System;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEngine;
using Object = UnityEngine.Object;

namespace World159.Editor {
    // The validated base vehicle is independent from any incomplete gameplay scene.
    // glTFast imports the exact original embedded GLB into native mesh/material assets.
    public static class World159OriginalVehicleEditor {
        const string Input = "Assets/Models/World159/OriginalCar.glb";
        const string Output = "Assets/Models/World159/OriginalCarBase.prefab";
        const string Sha = "c272098089d78c5cd9fd9f24ff50ee8acf8d932c55f2d55fc10adb6c8998966b";
        static readonly string[] Wheels = {"WheelFrontL","WheelFrontR","WheelRearL","WheelRearR"};
        static readonly Vector3[] WheelPositions = {
            new Vector3(.975493193f,.383759022f,-1.485680580f),
            new Vector3(-.976674914f,.383758962f,-1.483968496f),
            new Vector3(.982513666f,.383758962f,1.314062357f),
            new Vector3(-.981704831f,.383758962f,1.314062357f)
        };
        static Transform FindUnique(Transform root,string name) {
            var nodes = root.GetComponentsInChildren<Transform>(true).Where(t=>t.name==name).ToArray();
            if(nodes.Length!=1) throw new InvalidDataException("Original vehicle node not unique: "+name);
            return nodes[0];
        }
        static float WheelError(Transform root) {
            float error=0;
            for(int i=0;i<Wheels.Length;i++)
                error=Mathf.Max(error,Vector3.Distance(root.InverseTransformPoint(FindUnique(root,Wheels[i]).position),WheelPositions[i]));
            return error;
        }
        static long Triangles(Mesh m) {
            if(m==null) throw new InvalidDataException("Missing imported mesh");
            long count=0;
            for(int i=0;i<m.subMeshCount;i++) {
                if(m.GetTopology(i)!=MeshTopology.Triangles)throw new InvalidDataException("Non-triangle vehicle mesh");
                count+=(long)m.GetIndexCount(i)/3;
            }
            return count;
        }
        [MenuItem("WORLD159/Validate and create original base car prefab")]
        public static void CreateBasePrefab() {
            if(!File.Exists(Input))throw new FileNotFoundException("Run tools/original/extract_stage207_vehicle.py to restore exact GLB",Input);
            using(var input=File.OpenRead(Input))
            using(var sha=System.Security.Cryptography.SHA256.Create()) {
                string hash=BitConverter.ToString(sha.ComputeHash(input)).Replace("-","").ToLowerInvariant();
                if(hash!=Sha)throw new InvalidDataException("Original GLB SHA-256 mismatch");
            }
            GameObject asset=AssetDatabase.LoadAssetAtPath<GameObject>(Input);
            if(asset==null)throw new InvalidDataException("GLB is not imported. Check glTFast package and importer diagnostics.");
            GameObject wrapper=new GameObject("WORLD159_OriginalCarBase");
            try {
                GameObject car=Object.Instantiate(asset,wrapper.transform,false);
                car.name="OriginalCar";
                var filters=car.GetComponentsInChildren<MeshFilter>(true);
                var skinned=car.GetComponentsInChildren<SkinnedMeshRenderer>(true);
                long triangles=filters.Sum(f=>Triangles(f.sharedMesh))+skinned.Sum(f=>Triangles(f.sharedMesh));
                if(triangles!=213347L)throw new InvalidDataException("Source triangle count mismatch: "+triangles);
                foreach(string n in new[]{"BodyRoofPanel","BodyPillars","BodyRearPanelsColor1","BodyWindshield"})FindUnique(wrapper.transform,n);
                // House and scene use the RH -> LH mirror-Z convention. Some glTFast versions mirror X.
                // Choose only the orientation verified against four original wheel centres.
                float a=WheelError(wrapper.transform);
                car.transform.localRotation=Quaternion.AngleAxis(180f,Vector3.up)*car.transform.localRotation;
                float b=WheelError(wrapper.transform);
                if(a<=b)car.transform.localRotation=Quaternion.AngleAxis(180f,Vector3.up)*car.transform.localRotation;
                float error=WheelError(wrapper.transform);
                if(error>.002f)throw new InvalidDataException("Original wheel centres differ > 2 mm: "+error);
                var existing=AssetDatabase.LoadAssetAtPath<GameObject>(Output);
                if(existing!=null)throw new InvalidOperationException("Remove or rename an older base prefab explicitly before regeneration.");
                var prefab=PrefabUtility.SaveAsPrefabAsset(wrapper,Output);
                if(prefab==null)throw new IOException("Native base prefab save failed");
                AssetDatabase.SaveAssets();
                Debug.Log($"U03_BASE_CAR_IMPORT_PASS: triangles={triangles}, wheelErrorM={error:F6}. Original procedural wings, pivots, paint/glass overrides, driving and rendering remain unverified.");
            } finally { Object.DestroyImmediate(wrapper); }
        }
        public static void BatchValidate() {
            try{CreateBasePrefab();EditorApplication.Exit(0);}
            catch(Exception e){Debug.LogException(e);EditorApplication.Exit(2);}
        }
    }
}
