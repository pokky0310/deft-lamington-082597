using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;
namespace World159.U05 {
    // Exact dimensions and positions from the user's tv() source: fixed rails and
    // vehicle pallet. Meshes combined by material instead of separate per-strip renderers.
    public sealed class World159U05Transfer : MonoBehaviour {
        public Transform pallet;
        public Transform[] liftParts;Vector3[] lowerPos;
        public SourcePoint[] points;Vector3 origin;
        readonly List<Material> materials=new List<Material>();readonly List<Mesh> meshes=new List<Mesh>();
        static Vector3 Mirror(SourcePoint p)=>new Vector3((float)p.X,(float)p.Y,-(float)p.Z);
        static Color Hex(int c)=>new Color32((byte)(c>>16),(byte)(c>>8),(byte)c,255);
        struct Box{public Vector3 center,size;public int material;public Box(Vector3 p,Vector3 s,int m){center=p;size=s;material=m;}}
        public void Build(SourcePoint[] path,Vector3 nativeOrigin){
            points=path;origin=nativeOrigin;transform.position=origin;
            var fixedBoxes=new List<Box>();var palletBoxes=new List<Box>();
            void Add(List<Box> list,double x,double y,double z,double a,double b,double c,int m)=>list.Add(new Box(new Vector3((float)x,(float)y,(float)-z),new Vector3((float)a,(float)b,(float)c),m));
            for(double x=-3.7;x<3.8;x+=.28)Add(palletBoxes,x,-.08,0,.13,.17,7.8,0);
            foreach(double x in new[]{-3.75,3.75})Add(palletBoxes,0,-.2,x,7.8,.35,.24,0);
            foreach(double x in new[]{-3.8,3.8})Add(palletBoxes,x,.02,0,.05,.04,7.8,2);
            for(int i=0;i+1<path.Length;i++){
                var a=path[i];var b=path[i+1];var diff=b-a;var center=SourcePoint.Lerp(a,b,.5);double len=diff.Length;
                if(Math.Abs(diff.Y)>.1){foreach(double x in new[]{-4.2,4.2})foreach(double z in new[]{-4.2,4.2})Add(fixedBoxes,center.X+x,center.Y,center.Z+z,.22,len+.9,.22,0);continue;}
                bool alongX=Math.Abs(diff.X)>.1;Add(fixedBoxes,center.X,center.Y-.55,center.Z,alongX?len+8.4:8.4,.48,alongX?8.4:len+8.4,1);
                foreach(double sign in new[]{-1.0,1.0}){
                    Add(fixedBoxes,center.X+(alongX?0:3.5*sign),center.Y-.3,center.Z+(alongX?3.5*sign:0),alongX?len:.15,.15,alongX?.15:len,0);
                    Add(fixedBoxes,center.X+(alongX?0:4.1*sign),center.Y-.25,center.Z+(alongX?4.1*sign:0),alongX?len:.05,.04,alongX?.05:len,2);
                }
            }
            Shader lit=Shader.Find("Universal Render Pipeline/Lit");if(!lit)lit=Shader.Find("Standard");
            Shader unlit=Shader.Find("Universal Render Pipeline/Unlit");if(!unlit)unlit=lit;
            if(!lit)throw new InvalidOperationException("No render pipeline shader for transfer model");
            foreach(var pair in new[]{(5464942,lit),(4343883,lit),(8836299,unlit)}){var mat=new Material(pair.Item2);mat.color=Hex(pair.Item1);materials.Add(mat);}
            var cube=GameObject.CreatePrimitive(PrimitiveType.Cube);var mesh=cube.GetComponent<MeshFilter>().sharedMesh;
            cube.SetActive(false);Destroy(cube);
            void Make(Transform parent,List<Box> boxes){
                for(int m=0;m<materials.Count;m++){
                    var list=new List<CombineInstance>();foreach(var b in boxes)if(b.material==m)list.Add(new CombineInstance{mesh=mesh,transform=Matrix4x4.TRS(b.center,Quaternion.identity,b.size)});
                    if(list.Count==0)continue;var combined=new Mesh{indexFormat=IndexFormat.UInt32};combined.CombineMeshes(list.ToArray(),true,true);meshes.Add(combined);
                    var g=new GameObject("Source transfer material "+m);g.transform.SetParent(parent,false);g.AddComponent<MeshFilter>().sharedMesh=combined;g.AddComponent<MeshRenderer>().sharedMaterial=materials[m];
                }
            }
            Make(transform,fixedBoxes);var sun=new GameObject("Original transfer directional");sun.transform.SetParent(transform,false);sun.transform.rotation=Quaternion.LookRotation(new Vector3(-8,-12,6));var light=sun.AddComponent<Light>();light.type=LightType.Directional;light.color=Hex(16771533);light.intensity=2;light.shadows=LightShadows.None;pallet=new GameObject("Original vehicle transfer pallet").transform;pallet.SetParent(transform,false);Make(pallet,palletBoxes);
            gameObject.SetActive(false);
        }
        public void BindLift(Transform[] parts){
            liftParts=parts;lowerPos=new Vector3[parts.Length];for(int i=0;i<parts.Length;i++)lowerPos[i]=parts[i].position;
        }
        public void Lift(double level){if(liftParts!=null)for(int i=0;i<liftParts.Length;i++)liftParts[i].position=lowerPos[i]+Vector3.up*(float)(level-DrivingRules.LowerLevel);}
        public SourcePoint Sample(double fraction){var p=DrivingRules.Path(points,fraction);pallet.localPosition=Mirror(p);return p;}
        void OnDestroy(){foreach(var m in meshes)if(m)Destroy(m);foreach(var m in materials)if(m)Destroy(m);}
    }
}
