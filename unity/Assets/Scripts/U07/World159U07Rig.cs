using System;
using System.Collections.Generic;
using UnityEngine;
namespace World159.U07 {
    // Full original NEXUS hierarchy; only the 33 source animated transforms and 2 ring meshes are updated.
    public sealed class World159U07Rig : MonoBehaviour {
        public NexusMorph State{get;private set;}=new NexusMorph();
        RigData data;Transform[] nodes;bool mirrorX;
        readonly List<Mesh> meshes=new List<Mesh>();readonly List<Vector3[]> vertices=new List<Vector3[]>();
        double lastWidth=double.NaN,lastDepth=double.NaN;
        public bool Ready{get;private set;}
        static Vector3 V(Vec p,bool x)=>new Vector3((float)(x?-p.x:p.x),(float)p.y,(float)(x?p.z:-p.z));
        static Quaternion Q(Quat q,bool x)=>new Quaternion((float)(x?q.x:-q.x),(float)-q.y,(float)(x?-q.z:q.z),(float)q.w);
        static Vector3 Scale(Vec s)=>new Vector3((float)s.x,(float)s.y,(float)s.z);
        public void Initialize(){
            if(Ready)return;
            var asset=Resources.Load<TextAsset>("World159/U07/nexus-rig");if(!asset)throw new InvalidOperationException("NEXUS source animation data missing");
            data=JsonUtility.FromJson<RigData>(asset.text);var binding=GetComponent<World159SourceBindings>();
            if(!binding||data==null||data.schema!="W159_NEXUS_MORPH_1"||data.nodeCount!=176||binding.entries.Length!=data.nodeCount||binding.sourceRoot!=data.sourceRoot||data.nodes.Length!=35)throw new InvalidOperationException("NEXUS original subtree mismatch");
            nodes=new Transform[data.nodes.Length];double ex=0,ez=0;
            for(int i=0;i<nodes.Length;i++){var row=data.nodes[i];if(!binding.TryGetSourceTransform(row.uuid,out nodes[i]))throw new InvalidOperationException("Missing NEXUS source part "+row.role);var a=row.capturePosition;var p=new Vec(a[0],a[1],a[2]);ex+=Vector3.Distance(nodes[i].localPosition,V(p,true));ez+=Vector3.Distance(nodes[i].localPosition,V(p,false));}
            mirrorX=ex<=ez;if(Math.Min(ex,ez)>.15)throw new InvalidOperationException("NEXUS local reflection not verified");
            for(int i=0;i<nodes.Length;i++)if(data.nodes[i].role.StartsWith("band",StringComparison.Ordinal))CreateRing(nodes[i]);
            if(meshes.Count!=2)throw new InvalidOperationException("Original NEXUS ring mesh count mismatch");
            Ready=true;Tick(NexusMode.Land,0,true);
        }
        void CreateRing(Transform original){
            var filters=original.GetComponentsInChildren<MeshFilter>(true);var mats=new List<Material>();
            foreach(var f in filters){var rend=f.GetComponent<MeshRenderer>();if(rend){mats.AddRange(rend.sharedMaterials);rend.enabled=false;}}
            if(mats.Count!=2)throw new InvalidOperationException("Source ring two-material split unavailable");
            // Build the *original* 104-section dynamic annulus, preserving the original material groups.
            var mesh=new Mesh{name="Original NEXUS dynamic annulus"};mesh.MarkDynamic();
            var verts=new Vector3[105*4];var main=new List<int>(2400);var accents=new List<int>(240);
            for(int i=0;i<104;i++)for(int face=0;face<4;face++){int a=i*4+face,b=i*4+(face+1)%4;var list=i%11==0?accents:main;
                // handedness reflection flips winding
                list.Add(a);list.Add(a+4);list.Add(b);list.Add(b);list.Add(a+4);list.Add(b+4);
            }
            var go=new GameObject("NEXUS source ring profile");go.transform.SetParent(original,false);
            var mf=go.AddComponent<MeshFilter>();var mr=go.AddComponent<MeshRenderer>();mr.sharedMaterials=mats.ToArray();mr.shadowCastingMode=UnityEngine.Rendering.ShadowCastingMode.Off;
            mesh.vertices=verts;mesh.subMeshCount=2;mesh.SetTriangles(main,0);mesh.SetTriangles(accents,1);mf.sharedMesh=mesh;meshes.Add(mesh);vertices.Add(verts);
        }
        public void ResetGaragePose(){if(!Ready)return;State=new NexusMorph();Tick(NexusMode.Land,0,true);}
        public void Tick(NexusMode mode,double dt,bool park){
            if(!Ready)return;State.Update(mode,dt,park);
            for(int i=0;i<nodes.Length;i++){var t=nodes[i];var p=State.Pose(data.nodes[i]);
                t.localPosition=V(p.p,mirrorX);t.localRotation=Q(p.q,mirrorX);t.localScale=Scale(p.s);
                if(t.gameObject.activeSelf!=p.visible)t.gameObject.SetActive(p.visible);
            }
            double width=State.RingWidth,depth=State.RingDepth;
            if(double.IsNaN(lastWidth)||Math.Abs(width-lastWidth)>=1e-6||Math.Abs(depth-lastDepth)>=1e-6){
                lastWidth=width;lastDepth=depth;
                for(int j=0;j<meshes.Count;j++){var v=vertices[j];for(int i=0;i<v.Length;i++)v[i]=V(NexusMorph.RingVertex(i,width,depth),mirrorX);var m=meshes[j];m.vertices=v;m.RecalculateNormals();m.RecalculateBounds();}
            }
        }
        void OnDestroy(){foreach(var m in meshes)if(m)Destroy(m);}
    }
}
