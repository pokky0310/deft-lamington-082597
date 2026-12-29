using System;
namespace World159.U16 {
 public static class WaterRules {
  public static float Wave(string q)=>q=="low"?0f:q=="high"?1f:.63f;
  public static bool Match(float[] min,float[] max,float[] nativeMin,float[] nativeMax){
   if(min==null||max==null||nativeMin==null||nativeMax==null||min.Length!=3||max.Length!=3||nativeMin.Length!=3||nativeMax.Length!=3)return false;
   for(int k=0;k<3;k++){float a=k==2?-max[k]:min[k],b=k==2?-min[k]:max[k];float tolerance=Math.Max(.12f,Math.Abs(b-a)*.00001f);
    if(float.IsNaN(nativeMin[k])||float.IsNaN(nativeMax[k])||Math.Abs(nativeMin[k]-a)>tolerance||Math.Abs(nativeMax[k]-b)>tolerance)return false;}
   return true;
  }
 }
}
