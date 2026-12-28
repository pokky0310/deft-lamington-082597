using System;
namespace World159.U11 {
    // Sampled source trajectory, not inferred continuous source gameplay physics.
    public static class World159ModeTimeline {
        public static void Validate(float[] times) {
            if(times==null||times.Length==0)throw new ArgumentException("Mode has no source frames");
            for(int i=0;i<times.Length;i++)if(float.IsNaN(times[i])||float.IsInfinity(times[i])||times[i]<0||(i>0&&times[i]<=times[i-1]))throw new ArgumentException("Non-increasing source frame times");
        }
        public static void Bracket(float[] times,float t,out int a,out int b,out float blend) {
            if(times==null||times.Length==0||float.IsNaN(t)||float.IsInfinity(t))throw new ArgumentException("Invalid sample");
            if(t<=times[0]){a=b=0;blend=0;return;}
            if(t>=times[times.Length-1]){a=b=times.Length-1;blend=0;return;}
            int lo=0,hi=times.Length-1;
            while(hi-lo>1){int mid=lo+(hi-lo)/2;if(times[mid]<=t)lo=mid;else hi=mid;}
            if(t==times[lo]){a=b=lo;blend=0;return;}
            a=lo;b=hi;blend=(t-times[a])/(times[b]-times[a]);
        }
        public static int VisibleFrame(int a,int b,float blend)=>blend<.5f?a:b;
    }
}
