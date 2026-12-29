using System;
namespace World159.U17 {
 public sealed class RenderSampleSeries {
  readonly double[] intervals;int count,lastFrame=-1;double begin=-1,last=-1,sum;
  public RenderSampleSeries(int capacity=8192){if(capacity<1)throw new ArgumentOutOfRangeException();intervals=new double[capacity];}
  public int Count=>count;
  public double Elapsed=>begin<0?0:last-begin;
  public bool Start(double now,int frame){if(double.IsNaN(now)||double.IsInfinity(now)||now<0)return false;begin=last=now;lastFrame=frame;count=0;sum=0;return true;}
  public bool Add(double now,int frame){
   if(begin<0||frame<=lastFrame||now<=last||double.IsNaN(now)||double.IsInfinity(now)||count==intervals.Length)return false;
   double ms=(now-last)*1000;intervals[count++]=ms;sum+=ms;last=now;lastFrame=frame;return true;
  }
  public double AverageFps=>Elapsed>0?count/Elapsed:0;
  public double MeanMs=>count==0?0:sum/count;
  public double Percentile(double fraction){
   if(count==0)return 0;var copy=new double[count];Array.Copy(intervals,copy,count);Array.Sort(copy);
   return copy[Math.Max(0,Math.Min(count-1,(int)Math.Ceiling(count*fraction)-1))];
  }
  public bool Full=>count==intervals.Length;
 }
}
