using System;
using System.Collections.Generic;
using System.IO;
using System.IO.Compression;
using UnityEngine;
namespace World159.U11 {
    // Data-only source visual player. Do not substitute this for the current driving physics
    // until the source rig, materials and deformation have passed an actual Unity validation.
    [Serializable] public sealed class ModeNode { public string uuid,nativeName,geometry;public int parent;public bool visible; }
    [Serializable] public sealed class ModeMaterial { public string name;public float[] rgb;public float opacity;public bool visible; }
    [Serializable] public sealed class ModePose { public int i,parent,instanceCount;public float[] p,q,s,weights;public ModeMaterial[] appearance;public string geometry,dynamic; }
    [Serializable] public sealed class ModeFrame { public float t,min;public string actual;public ModePose[] poses; }
    [Serializable] public sealed class ModeTrack { public string mode;public ModeFrame[] frames; }
    [Serializable] public sealed class ModeDynamic { public string key,base64;public int positionCount;public bool normal; }
    [Serializable] public sealed class ModeChecks { public int parentChanges,geometryVariants,morphWeightChanges,appearanceChanges,instanceCountChanges,dynamicMissing,omittedDynamic,packerWarnings; }
    [Serializable] public sealed class ModeRigData {
        public string schema,id,sourceSha;public int root;public ModeNode[] nodes;public ModeTrack[] tracks;public ModeDynamic[] dynamic;public ModeChecks checks;public bool unityFidelityVerified;
        public static ModeRigData Read(TextAsset asset) {
            if(!asset)throw new ArgumentNullException(nameof(asset));
            using(var stream=new MemoryStream(asset.bytes,false))
            using(var zip=new GZipStream(stream,CompressionMode.Decompress))
            using(var reader=new StreamReader(zip))return JsonUtility.FromJson<ModeRigData>(reader.ReadToEnd());
        }
    }
    public sealed class World159U11ModeRig : MonoBehaviour {
        public TextAsset sourceRig;
        public bool PreviewReady{get;private set;}
        public bool CompleteVisualCoverage{get;private set;}
        public string Limitation{get;private set;}="";
        public string VehicleId=>data?.id;
        public IEnumerable<string> TrackNames=>tracks.Keys;
        const string Source="e1fb33e76d75ce7ba2bf41104de4fa77877edb84bfa6a2435ef16e1356d912a4";
        sealed class Track {
            public float[] times;public ModePose[][] frames;
        }
        sealed class Shape {
            public SkinnedMeshRenderer renderer;public int count;
        }
        ModeRigData data;Transform[] nodes;ModePose[] initial;Shape[][] shapes;bool mirrorX;
        readonly Dictionary<string,Track> tracks=new Dictionary<string,Track>(StringComparer.Ordinal);
        static bool Finite(float f)=>!float.IsNaN(f)&&!float.IsInfinity(f);
        static void Require(bool value,string message){if(!value)throw new InvalidDataException(message);}
        static void Vector(float[] a,int n){Require(a!=null&&a.Length==n,"Malformed original pose vector");foreach(float x in a)Require(Finite(x),"Non-finite original pose");}
        static Vector3 Pos(float[] p,bool x)=>new Vector3(x?-p[0]:p[0],p[1],x?p[2]:-p[2]);
        static Quaternion Rot(float[] q,bool x)=>new Quaternion(x?q[0]:-q[0],-q[1],x?-q[2]:q[2],q[3]);
        static Vector3 Scale(float[] s)=>new Vector3(s[0],s[1],s[2]);
        static float MatrixError(Transform t,ModePose p,bool x) {
            var a=Matrix4x4.TRS(t.localPosition,t.localRotation,t.localScale);
            var b=Matrix4x4.TRS(Pos(p.p,x),Rot(p.q,x),Scale(p.s));
            float e=0;for(int i=0;i<16;i++)e=Mathf.Max(e,Mathf.Abs(a[i]-b[i]));return e;
        }
        public void Initialize() {
            if(PreviewReady)return;
            data=ModeRigData.Read(sourceRig);
            var binding=GetComponent<World159SourceBindings>();
            Require(data!=null&&data.schema=="W159_U11_MODE_RIG_1"&&data.sourceSha==Source&&data.nodes!=null&&data.tracks!=null&&data.checks!=null&&binding&&binding.entries.Length==data.nodes.Length,"Source U11 union binding mismatch");
            int count=data.nodes.Length;
            Require(data.root>=0&&data.root<count&&binding.sourceRoot==data.nodes[data.root].uuid,"Original U11 root mismatch");
            nodes=new Transform[count];initial=new ModePose[count];shapes=new Shape[count][];
            var owner=new Dictionary<Transform,int>();
            for(int i=0;i<count;i++){
                Require(binding.TryGetSourceTransform(data.nodes[i].uuid,out nodes[i])&&nodes[i],"Original source part absent "+data.nodes[i].uuid);
                owner.Add(nodes[i],i);
            }
            tracks.Clear();
            foreach(var track in data.tracks){
                Require(track!=null&&!string.IsNullOrEmpty(track.mode)&&track.frames!=null&&track.frames.Length>0&&!tracks.ContainsKey(track.mode),"Original U11 track invalid");
                var ready=new Track{times=new float[track.frames.Length],frames=new ModePose[track.frames.Length][]};
                for(int k=0;k<track.frames.Length;k++){
                    var frame=track.frames[k];ready.times[k]=frame.t;var poses=new ModePose[count];var ancestors=new HashSet<int>{data.root};
                    Require(frame.poses!=null,"Original U11 frame missing poses");
                    foreach(var p in frame.poses){
                        Require(p.i>=0&&p.i<count&&p.i!=data.root&&!ancestors.Contains(p.i)&&ancestors.Contains(p.parent),"Original U11 frame hierarchy invalid");
                        Vector(p.p,3);Vector(p.q,4);Vector(p.s,3);
                        Require(Mathf.Abs(Quaternion.Dot(Rot(p.q,true),Rot(p.q,true))-1)<.002f,"Original U11 quaternion invalid");
                        if(p.weights!=null)foreach(float w in p.weights)Require(Finite(w),"Original U11 weight invalid");
                        poses[p.i]=p;ancestors.Add(p.i);if(initial[p.i]==null)initial[p.i]=p;
                    }
                    ready.frames[k]=poses;
                }
                World159ModeTimeline.Validate(ready.times);tracks.Add(track.mode,ready);
            }
            Require(tracks.ContainsKey("land")&&tracks.ContainsKey("air")&&tracks.ContainsKey("sea")&&tracks.ContainsKey("dive"),"Original U11 mode coverage incomplete");
            // The prefab importer applies a wrapper orbit in Y to bridge source world reflection.
            // Independently check every original local matrix; do not guess the import handedness.
            float ex=0,ez=0;int unsupportedShapes=0;
            for(int i=0;i<count;i++){
                if(i==data.root)continue;var p=initial[i];Require(p!=null,"Union node never visible");
                Require(nodes[i].parent==nodes[data.nodes[i].parent],"Imported hierarchy differs from source");
                ex=Mathf.Max(ex,MatrixError(nodes[i],p,true));ez=Mathf.Max(ez,MatrixError(nodes[i],p,false));
                var rows=new List<Shape>();
                foreach(var r in nodes[i].GetComponentsInChildren<SkinnedMeshRenderer>(true)){
                    Transform t=r.transform;while(t&&!owner.ContainsKey(t))t=t.parent;
                    if(t!=nodes[i]||!r.sharedMesh)continue;
                    if(r.sharedMesh.blendShapeCount>0)rows.Add(new Shape{renderer=r,count=r.sharedMesh.blendShapeCount});
                }
                shapes[i]=rows.ToArray();
                if(p.weights!=null&&p.weights.Length>0){
                    if(shapes[i].Length==0)unsupportedShapes++;
                    foreach(var row in shapes[i])if(row.count!=p.weights.Length)unsupportedShapes++;
                }
            }
            mirrorX=ex<=ez;Require(Mathf.Min(ex,ez)<.025f,"Original local matrices not verified: "+ex+" / "+ez);
            var c=data.checks;
            var lacks=new List<string>();
            if(c.geometryVariants>0)lacks.Add("source geometry replacement");
            if(data.dynamic!=null&&data.dynamic.Length>0||c.dynamicMissing>0||c.omittedDynamic>0)lacks.Add("dynamic source vertex deformation");
            if(c.instanceCountChanges>0)lacks.Add("source instance changes");
            if(c.appearanceChanges>0)lacks.Add("source material animation");
            if(unsupportedShapes>0)lacks.Add("unmatched blend shapes");
            if(c.packerWarnings>0)lacks.Add("source conversion warnings");
            Limitation=string.Join("; ",lacks);
            CompleteVisualCoverage=lacks.Count==0;
            PreviewReady=true;Apply("land",0);
        }
        public float Duration(string mode) {
            if(!tracks.TryGetValue(mode,out var track))throw new ArgumentException("Mode not captured",nameof(mode));
            return track.times[track.times.Length-1];
        }
        public void Apply(string mode,float time) {
            if(!PreviewReady)throw new InvalidOperationException("Initialize the imported source rig first");
            if(!tracks.TryGetValue(mode,out var track))throw new ArgumentException("Mode not captured",nameof(mode));
            World159ModeTimeline.Bracket(track.times,time,out int ia,out int ib,out float blend);
            var a=track.frames[ia];var b=track.frames[ib];var visible=track.frames[World159ModeTimeline.VisibleFrame(ia,ib,blend)];
            // Set parent and local pose while inactive, then expose only the source sample visibility.
            // A source node absent from a sample must not remain visible from a previous mode.
            for(int i=0;i<nodes.Length;i++){
                if(i==data.root)continue;
                var v=visible[i];var pa=a[i];var pb=b[i];var p=v??pa??pb;
                if(p==null)continue;
                Transform node=nodes[i],parent=nodes[p.parent];
                if(node.parent!=parent)node.SetParent(parent,false);
                bool smooth=pa!=null&&pb!=null&&pa.parent==pb.parent;
                node.localPosition=smooth?Vector3.LerpUnclamped(Pos(pa.p,mirrorX),Pos(pb.p,mirrorX),blend):Pos(p.p,mirrorX);
                node.localRotation=smooth?Quaternion.SlerpUnclamped(Rot(pa.q,mirrorX),Rot(pb.q,mirrorX),blend):Rot(p.q,mirrorX);
                node.localScale=smooth?Vector3.LerpUnclamped(Scale(pa.s),Scale(pb.s),blend):Scale(p.s);
                if(p.weights!=null)foreach(var shape in shapes[i]){
                    if(shape.count!=p.weights.Length)continue;
                    bool interpolate=smooth&&pa.weights!=null&&pb.weights!=null&&pa.weights.Length==shape.count&&pb.weights.Length==shape.count;
                    for(int k=0;k<shape.count;k++)shape.renderer.SetBlendShapeWeight(k,100*(interpolate?Mathf.LerpUnclamped(pa.weights[k],pb.weights[k],blend):p.weights[k]));
                }
            }
            for(int i=0;i<nodes.Length;i++){
                if(i==data.root)continue;bool show=visible[i]!=null;
                if(nodes[i].gameObject.activeSelf!=show)nodes[i].gameObject.SetActive(show);
            }
        }
        // Exact source samples can be verified without claiming interpolation/physics parity.
        public void VerifySample(string mode,int frameIndex) {
            var track=tracks[mode];if(frameIndex<0||frameIndex>=track.times.Length)throw new ArgumentOutOfRangeException(nameof(frameIndex));
            Apply(mode,track.times[frameIndex]);var expected=track.frames[frameIndex];
            for(int i=0;i<nodes.Length;i++){
                if(i==data.root)continue;
                var p=expected[i];Require(nodes[i].gameObject.activeSelf==(p!=null),"Source visibility mismatch "+data.nodes[i].uuid);
                if(p==null)continue;
                Require(nodes[i].parent==nodes[p.parent]&&MatrixError(nodes[i],p,mirrorX)<.001f,"Source transform mismatch "+data.nodes[i].uuid);
            }
        }
        public bool HasTrack(string mode)=>PreviewReady&&tracks.ContainsKey(mode);
        public float LandMinimum=>PreviewReady?data.tracks[Array.FindIndex(data.tracks,t=>t.mode=="land")].frames[0].min:0;
        public int FrameCount(string mode)=>tracks[mode].times.Length;
    }
}
