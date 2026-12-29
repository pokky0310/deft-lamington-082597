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
  Console.WriteLine("WORLD159_U16_BOOT_QA_PASS 8 original photos, 5s interval, real scene progress, immediate playable gate");
 }
}
