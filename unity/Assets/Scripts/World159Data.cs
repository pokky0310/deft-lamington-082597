using System;
using System.Collections.Generic;
using System.IO;
using System.Text;

namespace World159 {
    // The binary reader is independent of Unity, so the exact runtime parser is testable in .NET CI.
    public static class World159Data {
        public sealed class Batch { public string Name; public int Material; public float[] Origin, Positions; public byte[] Colors; public int[] Indices; public Batch Far; }
        public sealed class Collision { public string Name; public float[] Positions; public int[] Indices; }
        public sealed class Box { public string Name; public float[] Min, Max; }
        public sealed class House { public Batch[] Batches; public Collision[] Collisions; public Box[] Boxes; }
        public sealed class Clip {
            public string Name; public int Frames, Vertices; public float Rate; public float[] Min, Step; public ushort[] Samples;
            public void Sample(float seconds, bool loop, float[] dest) {
                if (dest.Length != Vertices*3) throw new ArgumentException("Pose buffer size");
                double f=Math.Max(0.0,seconds*Rate); if (!loop) f=Math.Min(Frames-1,f); else f%=Frames;
                int i=(int)Math.Floor(f), j=loop?(i+1)%Frames:Math.Min(Frames-1,i+1), prev=loop?(i+Frames-1)%Frames:Math.Max(0,i-1), next=loop?(j+1)%Frames:Math.Min(Frames-1,j+1);
                float w=(float)(f-Math.Floor(f)); int n=Vertices*3, a=prev*n,b=i*n,c=j*n,d=next*n;
                // Original WORLD119 Catmull-Rom interpolation; quantized samples decode per axis, no allocations.
                for(int k=0;k<n;k++) { float A=Samples[a+k],B=Samples[b+k],C=Samples[c+k],D=Samples[d+k]; float q=B+.5f*w*(C-A+w*(2*A-5*B+4*C-D+w*(-A+3*B-3*C+D))); int axis=k%3; dest[k]=Min[axis]+q*Step[axis]; }
            }
        }
        public sealed class Avatar { public int Vertices; public int[] Map, Indices; public float[] UV; public Dictionary<string,Clip> Clips; }
        static void Require(bool v,string message) { if(!v)throw new InvalidDataException(message); }
        static int Count(BinaryReader r,int max) { uint v=r.ReadUInt32();Require(v<=max,"Count overflow");return (int)v; }
        static string Name(BinaryReader r) { int n=r.ReadUInt16();Require(n>0&&n<=1024,"Bad name");return Encoding.UTF8.GetString(Bytes(r,n)); }
        static byte[] Bytes(BinaryReader r,int n) { byte[] b=r.ReadBytes(n);Require(b.Length==n,"Truncated input");return b; }
        static void Need(BinaryReader r,long bytes) { Require(bytes>=0&&bytes<=r.BaseStream.Length-r.BaseStream.Position,"Truncated array"); }
        static float[] Floats(BinaryReader r,int n) { Need(r,(long)n*4);float[] a=new float[n];for(int i=0;i<n;i++){a[i]=r.ReadSingle();Require(!float.IsNaN(a[i])&&!float.IsInfinity(a[i]),"Nonfinite coordinate");}return a; }
        static int[] Ids(BinaryReader r,int n,int count) { Need(r,(long)n*4);int[] a=new int[n];for(int i=0;i<n;i++){uint x=r.ReadUInt32();Require(x<count,"Index out of range");a[i]=(int)x;}return a; }
        // Bulk-copy the little-endian quantized animation payload in fixed 64 KiB chunks.
        // Identical ushort values, no extra full-sized payload allocation, portable scalar fallback.
        static void ReadSamples(BinaryReader r,ushort[] result,byte[] scratch) {
            long length=(long)result.Length*2;Need(r,length);
            if(!BitConverter.IsLittleEndian){for(int i=0;i<result.Length;i++)result[i]=r.ReadUInt16();return;}
            int total=checked(result.Length*2),offset=0;
            while(offset<total){
                int count=Math.Min(scratch.Length,total-offset),read=0;
                while(read<count){int n=r.Read(scratch,read,count-read);Require(n>0,"Truncated sample array");read+=n;}
                Buffer.BlockCopy(scratch,0,result,offset,count);offset+=count;
            }
        }
        static void Header(BinaryReader r,string magic) { Require(Encoding.ASCII.GetString(Bytes(r,8))==magic,"Wrong asset version"); }
        static void Done(BinaryReader r){Require(r.BaseStream.Position==r.BaseStream.Length,"Unexpected trailing bytes");}
        public static House ReadHouse(Stream stream) {
            using(var r=new BinaryReader(stream,Encoding.UTF8,true)) {
                string version=Encoding.ASCII.GetString(Bytes(r,8));Require(version=="W159H001"||version=="W159H002","Wrong house version");int nb=Count(r,20000),nc=Count(r,64),nx=Count(r,20000);Require(nb>0&&nc>0,"Empty house");var house=new House{Batches=new Batch[nb],Collisions=new Collision[nc],Boxes=new Box[nx]};
                for(int i=0;i<nb;i++){var b=new Batch{Name=Name(r),Material=r.ReadByte()};Require(b.Material<=1,"Invalid material");int v=Count(r,5000000),n=Count(r,18000000);Require(v>0&&n>0&&n%3==0,"Invalid batch geometry");b.Origin=Floats(r,3);b.Positions=Floats(r,checked(v*3));b.Colors=Bytes(r,checked(v*4));b.Indices=Ids(r,n,v);house.Batches[i]=b;}
                for(int i=0;i<nc;i++){var c=new Collision{Name=Name(r)};int v=Count(r,5000000),n=Count(r,18000000);Require(v>0&&n>0&&n%3==0,"Invalid collision geometry");c.Positions=Floats(r,checked(v*3));c.Indices=Ids(r,n,v);house.Collisions[i]=c;}
                for(int i=0;i<nx;i++){var b=new Box{Name=Name(r),Min=Floats(r,3),Max=Floats(r,3)};for(int k=0;k<3;k++)Require(b.Max[k]>=b.Min[k],"Invalid box bounds");house.Boxes[i]=b;}
                if(version=="W159H002"){
                    int variants=Count(r,nb);for(int j=0;j<variants;j++){
                        int index=Count(r,nb-1);var b=house.Batches[index];Require(b.Material==0&&b.Far==null,"Invalid/duplicate far variant");
                        int nv=Count(r,5000000),ni=Count(r,18000000);Require(nv>0&&ni>0&&ni%3==0&&ni<b.Indices.Length,"Invalid far geometry");
                        b.Far=new Batch{Name=b.Name+"_far",Material=b.Material,Origin=b.Origin,Positions=Floats(r,checked(nv*3)),Colors=Bytes(r,checked(nv*4)),Indices=Ids(r,ni,nv)};
                    }
                }
                Done(r);return house;
            }
        }
        public static Avatar ReadAvatar(Stream stream) {
            using(var r=new BinaryReader(stream,Encoding.UTF8,true)) {
                Header(r,"W159A001");int nv=Count(r,1000000),n=Count(r,2500000),ix=Count(r,12000000),nc=Count(r,64);Require(nv>0&&n>0&&ix>0&&ix%3==0&&nc>0,"Empty avatar");var a=new Avatar{Vertices=nv,Map=Ids(r,n,nv),UV=Floats(r,checked(n*2)),Indices=Ids(r,ix,n),Clips=new Dictionary<string,Clip>(StringComparer.Ordinal)};
                var scratch=new byte[65536];
                for(int i=0;i<nc;i++){var c=new Clip{Name=Name(r),Frames=Count(r,2000),Vertices=nv,Rate=r.ReadSingle()};Require(c.Frames>0&&c.Rate>0&&c.Rate<=120,"Invalid clip");c.Min=Floats(r,3);c.Step=Floats(r,3);foreach(float v in c.Step)Require(v>0,"Invalid quantization scale");int len=checked(c.Frames*nv*3);Need(r,(long)len*2);c.Samples=new ushort[len];ReadSamples(r,c.Samples,scratch);Require(!a.Clips.ContainsKey(c.Name),"Duplicate clip");a.Clips.Add(c.Name,c);}
                foreach(string clip in new[]{"idle","walk","run","jump"})Require(a.Clips.ContainsKey(clip),"Missing motion: "+clip);
                Done(r);return a;
            }
        }
    }
}

