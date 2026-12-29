using System;
using System.IO;
using System.Text.Json;
using World159.U16;
static class Program {
 static void Check(bool value,string name){if(!value)throw new Exception(name);}
 static void Main(){
  var manifest=JsonDocument.Parse(File.ReadAllText("unity/Assets/Resources/World159/U15/History/history.json")).RootElement;
  Check(manifest.GetProperty("boot").GetArrayLength()==BootRules.PhotoCount,"original boot inventory");
  for(int i=0;i<8;i++){Check(BootRules.PhotoIndex(5*i)==i,"start slide "+i);Check(BootRules.PhotoIndex(5*i+4.999)==i,"slide interval "+i);}
  Check(BootRules.PhotoIndex(40)==0&&BootRules.PhotoIndex(44.999)==0&&BootRules.PhotoIndex(45)==1,"wrap");
  Check(BootRules.PhotoIndex(-1)==0&&BootRules.PhotoIndex(double.NaN)==0,"invalid time");
  Check(BootRules.Percent(.1f,false,false)==10&&BootRules.Percent(.5f,false,false)==50,"actual progress");
  Check(BootRules.Percent(.95f,true,false)==90&&BootRules.Percent(1,true,true)==100,"playable gate");
  Check(BootRules.Percent(0,false,true)==100,"no minimum startup delay");
  var w=JsonDocument.Parse(File.ReadAllText("unity/Assets/Resources/World159/U16/surface-catalog.json")).RootElement;
  Check(w.GetProperty("surfaces").GetArrayLength()==9&&w.GetProperty("shoreline").GetArrayLength()==256,"original water inventory");
  Check(WaterRules.Wave("low")==0&&WaterRules.Wave("medium")==.63f&&WaterRules.Wave("high")==1,"original phase4Wave values");
  foreach(var row in w.GetProperty("surfaces").EnumerateArray()){var a=JsonSerializer.Deserialize<float[]>(row.GetProperty("minimum"));var b=JsonSerializer.Deserialize<float[]>(row.GetProperty("maximum"));var lo=new[]{a[0],a[1],-b[2]};var hi=new[]{b[0],b[1],-a[2]};Check(WaterRules.Match(a,b,lo,hi),"mirror source water bounds");lo[0]+=2;Check(!WaterRules.Match(a,b,lo,hi),"wrong mesh rejected");}
  var roofs=JsonDocument.Parse(File.ReadAllText("unity/Assets/Resources/World159/U16/roof-catalog.json")).RootElement.GetProperty("cars");
  int eligible=0;foreach(var row in roofs.EnumerateArray())if(row.GetProperty("eligible").GetBoolean())eligible++;
  Check(roofs.GetArrayLength()==27&&eligible==19,"exact visible roof eligibility");
  Check(RoofRules.PanelFade(0)==0&&RoofRules.PanelFade(1)>.998&&RoofRules.RearFade(0)==0&&RoofRules.RearFade(1)>.997,"source visibility endpoints");
  Check(RoofRules.Step(0,true,.1)>0&&RoofRules.Step(1,false,.1)<1,"reversible animation");
  Check(Math.Abs(RoofRules.Step(0,true,1.125)-.5)<1e-8&&RoofRules.Step(0,true,2.25)==1&&RoofRules.Step(1,false,2.25)==0,"exact original 2.25-second linear roof advance");
  Check(Math.Abs(RoofRules.Ease(.25)-.15625)<1e-8,"exact source qz smoothstep");
  Console.WriteLine("WORLD159_U16_ROOF_QA_PASS 19 eligible original vehicles, 8 non-eligible");
  Console.WriteLine("WORLD159_U16_WATER_QA_PASS nine source mesh bounds and three exact quality levels");
  Console.WriteLine("WORLD159_U16_BOOT_QA_PASS 8 original photos, 5s interval, real scene progress, immediate playable gate");
 }
}
