using System;
using System.IO;
using UnityEngine;
using UnityEngine.Rendering;
namespace World159 {
    public sealed class World159Avatar : IDisposable {
        public readonly GameObject Object;
        readonly World159Data.Avatar data; readonly Mesh mesh; readonly Material material; readonly MeshRenderer renderer; readonly float[] pose, previous; readonly Vector3[] vertices;
        string current="idle"; float time=0,blend=1,accum=0; bool initialized=false,lastCrouch=false;
        public World159Avatar(string gender, Transform parent) {
            var bytes=Resources.Load<TextAsset>("World159/avatar_"+gender);var texture=Resources.Load<Texture2D>("World159/avatar_"+gender+"_tex");
            if(bytes==null||texture==null)throw new InvalidDataException("Avatar data/texture missing: "+gender);
            using(var stream=new MemoryStream(bytes.bytes,false))data=World159Data.ReadAvatar(stream);
            Resources.UnloadAsset(bytes);
            pose=new float[data.Vertices*3];previous=new float[pose.Length];vertices=new Vector3[data.Map.Length];
            Object=new GameObject("Original WORLD159 "+gender);Object.transform.SetParent(parent,false);
            mesh=new Mesh{name="Original "+gender+" vertex animation",indexFormat=vertices.Length>65535?IndexFormat.UInt32:IndexFormat.UInt16};mesh.MarkDynamic();
            var uv=new Vector2[vertices.Length];for(int i=0;i<uv.Length;i++)uv[i]=new Vector2(data.UV[i*2],data.UV[i*2+1]);
            mesh.vertices=vertices;mesh.uv=uv;mesh.SetTriangles(data.Indices,0,false);mesh.bounds=new Bounds(new Vector3(0,1,0),new Vector3(3.2f,3.2f,3.2f));
            Object.AddComponent<MeshFilter>().sharedMesh=mesh;renderer=Object.AddComponent<MeshRenderer>();var shader=Shader.Find("WORLD159/MobileUnlit");if(shader==null)throw new InvalidDataException("Mobile shader not imported");material=new Material(shader){name="Original "+gender+" texture",mainTexture=texture};material.SetFloat("_VertexColor",0);renderer.sharedMaterial=material;renderer.shadowCastingMode=ShadowCastingMode.Off;renderer.receiveShadows=false;renderer.lightProbeUsage=LightProbeUsage.Off;renderer.reflectionProbeUsage=ReflectionProbeUsage.Off;
            Step("idle",0,0,false,0,true);
        }
        public bool Visible {set{if(value&&!renderer.enabled)initialized=false;renderer.enabled=value;}}
        // Keep source motion, cache buffers, and update deformed mesh at 30Hz. Motion physics remains independent.
        public void Step(string state,float dt,float speed,bool crouch,float airborneTime,bool force=false) {
            if(!data.Clips.ContainsKey(state))state="idle";
            if(lastCrouch!=crouch){lastCrouch=crouch;force=true;}
            if(state!=current){Array.Copy(pose,previous,pose.Length);current=state;time=0;blend=0;force=true;}
            time+=dt*(state=="walk"?Mathf.Clamp(speed/3f,.5f,1.5f):state=="run"?Mathf.Clamp(speed/5f,.5f,1.5f):1f);blend=Mathf.Min(1,blend+dt/.20f);accum+=dt;
            if(!renderer.enabled&&!force)return;
            if(state=="idle"&&initialized&&blend>=1&&!force)return;
            if(accum<1f/30f&&initialized&&!force)return;accum=0;
            var clip=data.Clips[state];float t=state=="jump"?Mathf.Clamp(airborneTime,0,(clip.Frames-1)/clip.Rate):time;clip.Sample(t,state=="walk"||state=="run",pose);
            if(blend<1){float u=blend*blend*(3-2*blend);for(int i=0;i<pose.Length;i++)pose[i]=Mathf.Lerp(previous[i],pose[i],u);}
            float floor=float.PositiveInfinity;for(int i=1;i<pose.Length;i+=3)floor=Mathf.Min(floor,pose[i]);
            float squash=crouch ? .63f : 1f;
            for(int i=0;i<vertices.Length;i++){int j=data.Map[i]*3;vertices[i]=new Vector3(pose[j],(pose[j+1]-floor)*squash,pose[j+2]);}
            mesh.vertices=vertices;mesh.bounds=new Bounds(new Vector3(0,1,0),new Vector3(3.2f,3.2f,3.2f));initialized=true;
        }
        public void Dispose(){if(Object!=null)UnityEngine.Object.Destroy(Object);if(mesh!=null)UnityEngine.Object.Destroy(mesh);if(material!=null)UnityEngine.Object.Destroy(material);}
    }
}
