using System;
namespace World159.U16 {
 public static class RoofRules {
  public static double Clamp(double x)=>Math.Max(0,Math.Min(1,x));
  public static double Ease(double x){x=Clamp(x);return x*x*(3-2*x);}
  public static double PanelFade(double eased)=>Ease((eased-.58)/.42);
  public static double RearFade(double eased)=>Ease((eased-.04)/.84);
  public static double Step(double current,bool open,double dt){double goal=open?1:0;double next=Clamp(current+Math.Sign(goal-current)*Math.Max(0,dt)/2.25);return Math.Abs(next-goal)<.001?goal:next;}
 }
}
