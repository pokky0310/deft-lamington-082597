using System;
using System.IO;
using System.Linq;
using System.Text.Json;
using World159.U12;
class Program{
 static void Check(bool ok,string name){if(!ok)throw new Exception(name);}
 static void Main(string[] args){
  var data=JsonSerializer.Deserialize<SourceSettingsCatalog>(File.ReadAllText(args[0]),new JsonSerializerOptions{IncludeFields=true});
  data.Validate();var model=new SettingsModel(data,new[]{"jump","settings","move"});Check(data.controls.Length==43,"source count");
  foreach(var spec in data.controls){if(spec.kind=="action")continue;Check(model.Get(spec.id)==spec.defaultValue,"default "+spec.id);
    if(spec.kind=="select"){foreach(var o in spec.options){model.Set(spec.id,o.value);Check(model.Get(spec.id)==o.value,"source enum "+spec.id);}model.Set(spec.id,"not-a-source-value");Check(model.Get(spec.id)==spec.defaultValue,"fallback "+spec.id);}
    if(spec.kind=="range"){model.Set(spec.id,"-10000");Check(Math.Abs(model.Number(spec.id)-spec.min)<.001f,"min "+spec.id);model.Set(spec.id,"10000");Check(Math.Abs(model.Number(spec.id)-spec.max)<.001f,"max "+spec.id);model.Set(spec.id,"NaN");Check(model.Get(spec.id)==spec.defaultValue,"nonfinite "+spec.id);}
    if(spec.kind=="bool"){model.Set(spec.id,"true");Check(model.Bool(spec.id),"toggle on");model.Set(spec.id,"false");Check(!model.Bool(spec.id),"toggle off");model.Set(spec.id,"invalid");Check(model.Get(spec.id)==spec.defaultValue,"toggle fallback");}}
  Check(model.Get("trafficCount55")=="18"&&model.Get("planes58")=="3"&&model.Get("fish58")=="48"&&model.Get("shipCount62")=="6","original counts");
  Check(model.SetLayout(new LayoutOverride{key="jump",mode="walk",orientation="landscape",x=-3,y=9,scale=2,opacity=.1f}),"layout accepted");
  var p=model.GetLayout("jump","walk","landscape");Check(p.x==0&&p.y==1&&p.scale==1.5f&&p.opacity==.35f,"source bounds");
  Check(!model.SetLayout(new LayoutOverride{key="unknown",mode="walk",orientation="landscape",x=.5f,y=.5f}),"unknown rejected");
  Check(!model.SetLayout(new LayoutOverride{key="jump",mode="walk",orientation="landscape",x=float.NaN,y=.5f}),"nonfinite placement");
  model.SetLayout(new LayoutOverride{key="jump",mode="walk",orientation="portrait",x=.6f,y=.7f,scale=1.05f,opacity=.8f});
  model.Set("cameraY83","true");model.Set("p4-volume",".67");
  var encoded=JsonSerializer.Serialize(model.Save(),new JsonSerializerOptions{IncludeFields=true});
  var copy=new SettingsModel(data,new[]{"jump","settings","move"});copy.Restore(JsonSerializer.Deserialize<SettingsSave>(encoded,new JsonSerializerOptions{IncludeFields=true}));
  Check(copy.Bool("cameraY83")&&Math.Abs(copy.Number("p4-volume")-.65f)<.001f,"persist rounded settings");
  Check(copy.GetLayout("jump","walk","portrait")!=null&&copy.GetLayout("jump","walk","landscape")!=null,"separate orientation");
  Check(copy.GetLayout("jump","drive","landscape")==null,"separate mode");copy.ResetLayout("walk","landscape");Check(copy.GetLayout("jump","walk","landscape")==null&&copy.GetLayout("jump","walk","portrait")!=null,"isolated reset");
  Console.WriteLine("U12_SETTINGS_RULES_PASS 43 source controls, defaults/options/ranges, clamping, persistence, independent orientation/mode placement");
 }
}
