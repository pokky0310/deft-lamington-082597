using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEngine;
using UnityEngine.Rendering;
using Object = UnityEngine.Object;

namespace World159.Editor {
    // Native prefab construction, intentionally gated by the original capture positions.
    // Does not pretend to implement lights, effects, layers, collision or gameplay.
    public static class World159CapturedSubtreeEditor {
        [Serializable] sealed class Binding {
            public string root;
            public World159SourceBindings.Entry[] nodes;
            public bool rootTransformReset;
            public string[] warnings;
        }

        [MenuItem("WORLD159/U03/Validate selected captured GLB and create prefab")]
        public static void ImportSelection() {
            string[] paths=Selection.objects.Select(AssetDatabase.GetAssetPath)
                .Where(p=>p.EndsWith(".glb",StringComparison.OrdinalIgnoreCase)).Distinct().ToArray();
            if(paths.Length==0)throw new InvalidOperationException("Select one or more captured GLB assets and keep the .binding.json sidecars adjacent.");
            foreach(string path in paths)CreatePrefab(path);
            AssetDatabase.SaveAssets();
        }
        static float Error(Transform root,World159SourceBindings.Entry[] nodes) {
            float max=0;
            foreach(var row in nodes) {
                float distance=Vector3.Distance(root.InverseTransformPoint(row.node.position),row.expectedPositionMirrorZ);
                if(float.IsNaN(distance)||float.IsInfinity(distance))return float.PositiveInfinity;
                max=Mathf.Max(max,distance);
            }
            return max;
        }
        static void ApplyRenderBindings(Transform root,Dictionary<Transform,World159SourceBindings.Entry> owner) {
            foreach(Renderer renderer in root.GetComponentsInChildren<Renderer>(true)) {
                Transform t=renderer.transform;
                while(t!=null&&!owner.ContainsKey(t))t=t.parent;
                if(t==null)throw new InvalidDataException("Renderer has no matching source node: "+renderer.name);
                var row=owner[t];
                renderer.shadowCastingMode=row.castShadow?ShadowCastingMode.On:ShadowCastingMode.Off;
                renderer.receiveShadows=row.receiveShadow;
                if(row.sourceDrawDisabled)renderer.enabled=false;
            }
        }
        public static void CreatePrefab(string glbPath) {
            string sidecar=Path.ChangeExtension(glbPath,".binding.json");
            if(!File.Exists(sidecar))throw new FileNotFoundException("Original source binding missing",sidecar);
            var data=JsonUtility.FromJson<Binding>(File.ReadAllText(sidecar));
            if(data==null||data.nodes==null||data.nodes.Length==0||string.IsNullOrEmpty(data.root))
                throw new InvalidDataException("Invalid source binding "+sidecar);
            var asset=AssetDatabase.LoadAssetAtPath<GameObject>(glbPath);
            if(asset==null)throw new InvalidOperationException("glTFast asset import was not successful: "+glbPath);
            string output=Path.ChangeExtension(glbPath,".native.prefab").Replace('\\','/');
            if(AssetDatabase.LoadAssetAtPath<GameObject>(output)!=null)
                throw new InvalidOperationException("Existing prefab preserved; explicitly rename it before re-import: "+output);
            var wrapper=new GameObject(Path.GetFileNameWithoutExtension(glbPath)+"_Native");
            try {
                GameObject instance=Object.Instantiate(asset,wrapper.transform,false);
                var all=instance.GetComponentsInChildren<Transform>(true).GroupBy(t=>t.name)
                    .ToDictionary(g=>g.Key,g=>g.ToArray(),StringComparer.Ordinal);
                var owners=new Dictionary<Transform,World159SourceBindings.Entry>();
                var ids=new HashSet<string>(StringComparer.Ordinal);
                foreach(var row in data.nodes) {
                    if(string.IsNullOrEmpty(row.uuid)||!ids.Add(row.uuid))throw new InvalidDataException("Duplicate or empty captured UUID");
                    if(!all.TryGetValue(row.nativeName,out var matches)||matches.Length!=1)
                        throw new InvalidDataException("Source node missing or ambiguous: "+row.nativeName);
                    row.node=matches[0];owners.Add(row.node,row);
                }
                if(!ids.Contains(data.root))throw new InvalidDataException("Missing source root in binding");
                // glTFast reflects X; our legacy world conversion reflects Z.
                // Independently measure all source node positions before choosing orientation.
                float a=Error(wrapper.transform,data.nodes);
                Quaternion original=instance.transform.localRotation;
                instance.transform.localRotation=Quaternion.AngleAxis(180f,Vector3.up)*original;
                float b=Error(wrapper.transform,data.nodes);
                // An origin-only asset cannot distinguish the two reflections by point position.
                // glTFast reflects X; retain the additional 180-degree Y rotation in a tie to reflect Z.
                if(a+1e-6f<b)instance.transform.localRotation=original;
                float error=Error(wrapper.transform,data.nodes);
                if(error>.015f)throw new InvalidDataException($"Source position mismatch > 1.5cm: {error:F6} m");
                ApplyRenderBindings(wrapper.transform,owners);
                foreach(var row in data.nodes)row.node.gameObject.SetActive(row.visible);
                var binding=wrapper.AddComponent<World159SourceBindings>();
                binding.sourceRoot=data.root;binding.entries=data.nodes;
                if(PrefabUtility.SaveAsPrefabAsset(wrapper,output)==null)throw new IOException("Prefab write failed "+output);
                Debug.Log($"U03_CAPTURE_BIND_PASS {glbPath}: {data.nodes.Length} source nodes, max coordinate error {error:F6}m. {data.warnings?.Length??0} source conversion warnings remain; not gameplay verification.");
            } finally {Object.DestroyImmediate(wrapper);}
        }
    }
}
