using System;
using UnityEngine;
namespace World159 {
    // One renderer per sector. Shared mesh swaps only: no object spawning or per-frame arrays.
    public sealed class World159HouseLod : MonoBehaviour {
        [SerializeField] MeshFilter[] sectors;
        [SerializeField] Mesh[] alternatives;
        Mesh[] near;
        Bounds[] bounds;
        bool[] far;
        Camera view;
        float next;
        int nearTriangles, currentTriangles;
        public bool enabledLod=true;
        public int FarCount {get; private set;}
        public int ActiveTriangles=>currentTriangles;
        public int NearTriangles=>nearTriangles;
        public int SectorCount=>alternatives==null?0:alternatives.Length;
        public int VariantCount {get {int n=0;if(alternatives!=null)foreach(var mesh in alternatives)if(mesh!=null)n++;return n;}}
        public void Configure(MeshFilter[] filters, Mesh[] meshes){sectors=filters;alternatives=meshes;}
        public void Initialize(Camera camera){
            view=camera;int n=sectors.Length;near=new Mesh[n];bounds=new Bounds[n];far=new bool[n];nearTriangles=0;currentTriangles=0;FarCount=0;
            for(int i=0;i<n;i++){
                near[i]=sectors[i].sharedMesh;nearTriangles+=(int)near[i].GetIndexCount(0)/3;
                var renderer=sectors[i].GetComponent<MeshRenderer>();bounds[i]=renderer.bounds;
                if(alternatives[i]!=null){
                    // Bounds in world space, include both variants to avoid switching while inside either.
                    Bounds b=alternatives[i].bounds;var t=sectors[i].transform;
                    for(int corner=0;corner<8;corner++){
                        Vector3 v=new Vector3((corner&1)==0?b.min.x:b.max.x,(corner&2)==0?b.min.y:b.max.y,(corner&4)==0?b.min.z:b.max.z);
                        bounds[i].Encapsulate(t.TransformPoint(v));
                    }
                }
            }
            currentTriangles=nearTriangles;next=0;
        }
        public void Refresh(bool force=false){
            if(view==null||near==null||(!force&&Time.unscaledTime<next))return;
            next=Time.unscaledTime+.15f;
            Vector3 camera=view.transform.position;int pixels=view.pixelHeight;float fov=view.fieldOfView;
            for(int i=0;i<near.Length;i++){
                if(alternatives[i]==null)continue;
                bool use=enabledLod&&World159LodPolicy.UseFar(Mathf.Sqrt(bounds[i].SqrDistance(camera)),pixels,fov,far[i]);
                if(use==far[i])continue;
                int old=(int)(far[i]?alternatives[i]:near[i]).GetIndexCount(0)/3,newCount=(int)(use?alternatives[i]:near[i]).GetIndexCount(0)/3;
                sectors[i].sharedMesh=use?alternatives[i]:near[i];far[i]=use;FarCount+=use?1:-1;currentTriangles+=newCount-old;
            }
        }
    }
}
