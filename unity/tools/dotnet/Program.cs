using System;
using System.IO;
using System.Linq;
using World159;
static class Program {
    static void Check(bool ok,string desc){if(!ok)throw new Exception(desc);}
    static int Main(string[] args){
        var root=args[0];World159Data.House h;using(var f=File.OpenRead(Path.Combine(root,"house.w159house")))h=World159Data.ReadHouse(f);
        Check(h.Batches.Length==260,"batch count");long triangles=h.Batches.Sum(x=>(long)x.Indices.Length/3);Check(triangles==1410409,"near triangles");int variants=h.Batches.Count(x=>x.Far!=null);long far=h.Batches.Sum(x=>(long)(x.Far??x).Indices.Length/3);Check(variants==40&&far==858775,"far variants/triangles");
        Check(!World159LodPolicy.UseFar(0,720,69,false),"near camera inside bounds");
        Check(!World159LodPolicy.UseFar(5,720,69,false),"near keeps detail");
        Check(World159LodPolicy.UseFar(40,720,69,false),"far selected");
        Check(!World159LodPolicy.UseFar(13,720,69,false)&&World159LodPolicy.UseFar(13,720,69,true),"LOD hysteresis");
        Check(!World159LodPolicy.UseFar(40,0,69,false),"invalid screen height");
        Check(!World159LodPolicy.UseFar(40,720,float.NaN,false),"invalid camera FOV");
        Console.WriteLine($"U02_CSHARP_LOD_PASS near={triangles} far={far} variants={variants}");Check(h.Collisions.Length==2&&h.Boxes.Length==122,"collision count");
        foreach(string name in new[]{"male","female"}){
            var path=Path.Combine(root,"avatar_"+name+".bytes");World159Data.Avatar a;using(var f=File.OpenRead(path))a=World159Data.ReadAvatar(f);
            Check(a.Clips.Count==7&&a.Indices.Length/3==(name=="male"?14238:27207),"avatar data inventory");float[] first=new float[a.Vertices*3],second=new float[first.Length],repeat=new float[first.Length];
            foreach(var pair in a.Clips){var c=pair.Value;c.Sample(0,false,first);c.Sample(.2f,false,second);Check(first.All(float.IsFinite)&&second.All(float.IsFinite),"finite motion coordinates");if(c.Frames>1)Check(second.Where((x,k)=>Math.Abs(x-first[k])>1e-5f).Any(),"motion frame changes: "+c.Name);if(c.Name=="walk"||c.Name=="run"){c.Sample(0,true,first);c.Sample(c.Frames/c.Rate,true,repeat);Check(repeat.Zip(first,(x,y)=>Math.Abs(x-y)).Max()<2e-5f,"loop wrap");}}
            var bytes=File.ReadAllBytes(path);using var truncated=new MemoryStream(bytes,0,bytes.Length-20,false);bool refused=false;try{World159Data.ReadAvatar(truncated);}catch(InvalidDataException){refused=true;}catch(EndOfStreamException){refused=true;}Check(refused,"truncated data rejection");Console.WriteLine($"U02_CSHARP_AVATAR_OK {name} tris={a.Indices.Length/3} seam_vertices={a.Map.Length} frames={a.Clips.Values.Sum(x=>x.Frames)}");
        }
        Console.WriteLine($"U02_CSHARP_DATA_PASS batches={h.Batches.Length} triangles={triangles} collision={h.Collisions.Length+h.Boxes.Length}; Unity Editor and runtime not tested");return 0;
    }
}
