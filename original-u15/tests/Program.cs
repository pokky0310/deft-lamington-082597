using System;
using System.IO;
using System.Linq;
using System.Collections.Generic;
using System.Text.Json;
using World159.U15;
static class Program {
 static void Check(bool v,string label){if(!v)throw new Exception(label);}
 static void Near(double a,double b,string label){if(Math.Abs(a-b)>.001||double.IsNaN(a))throw new Exception(label+" "+a+" != "+b);}
 static void Same(float[] a,JsonElement b,string name){Check(a.Length==3&&b.GetArrayLength()==3,name);for(int k=0;k<3;k++)Near(a[k],b[k].GetDouble(),name+"["+k+"]");}
 static void Main(){
  var options=new JsonSerializerOptions{IncludeFields=true};
  var c=JsonSerializer.Deserialize<OriginalCaptureCatalog>(File.ReadAllText("unity/Assets/Resources/World159/U15/capture-jobs.json"),options);
  Check(c.Valid(),"native manifest inventory");
  var p=JsonDocument.Parse(File.ReadAllText("original-u15/source-capture-proof.json")).RootElement;
  Check(p.GetProperty("sourceHash").GetString()==c.sourceHash,"source proof hash");
  var orig=p.GetProperty("originalAll").EnumerateArray().ToArray();
  var exact=c.all.Where(x=>x.sourceStatus=="exact").ToArray();
  Check(exact.Length==orig.Length&&orig.Length==85,"exact original world jobs");
  for(int i=0;i<orig.Length;i++){var o=orig[i];var n=exact[i];Check(n.area==o.GetProperty("area").GetString()&&n.view==o.GetProperty("view").GetString(),"world order "+i);Same(n.eye,o.GetProperty("eye"),"world eye");Same(n.target,o.GetProperty("target"),"world target");}
  var cmp=p.GetProperty("originalCompare").EnumerateArray().ToArray();Check(cmp.Length==c.compare.Length,"comparison count");
  string[] view={"front","front45","side","rear45","rear","top"};
  double[][] coords={new[]{0.0,1.65,7},new[]{4.3,2.85,5.4},new[]{7.0,2.25,0},new[]{4.3,2.75,-5.4},new[]{0.0,1.65,-7},new[]{0.0,8,.01}};
  var fleet=JsonDocument.Parse(File.ReadAllText("unity/Assets/Resources/World159/U10/fleet.json")).RootElement.GetProperty("cars").EnumerateArray().ToDictionary(x=>x.GetProperty("id").GetString(),x=>x.GetProperty("length").GetDouble());
  for(int i=0;i<cmp.Length;i++){var o=cmp[i];var n=c.compare[i];Check(n.car==o.GetProperty("car").GetString()&&n.view==view[i%6],"compare order "+i);Same(n.eye,o.GetProperty("eye"),"exact studio eye");Same(n.target,o.GetProperty("target"),"exact studio target");double v=fleet[n.car]/4.5;for(int k=0;k<3;k++)Near(n.eye[k],coords[i%6][k]*(k==1?1:v),"source tt formula");}
  var factory=p.GetProperty("factory").GetProperty("plots").EnumerateArray().ToArray();var fix=c.all.Where(x=>x.factoryAutoHeight).ToArray();Check(factory.Length==32&&fix.Length==128,"32 factory plots");
  for(int i=0;i<32;i++){var f=factory[i];double x=f.GetProperty("x").GetDouble(),z=f.GetProperty("z").GetDouble(),w=f.GetProperty("w").GetDouble(),d=f.GetProperty("d").GetDouble();
   var expected=new[]{new[]{x,1.25*Math.Max(w,d)+36,z+.1},i==10?new[]{-300.0,3.9,451}:i==11?new[]{-83.0,4.1,442}:new[]{x+.54*w,3.4,z-.68*d},new[]{x-.43*w,12,z-.61*d},new[]{x+1.47*w,40,z-1.56*d}};
   for(int j=0;j<4;j++){var n=fix[i*4+j];for(int k=0;k<3;k++)Near(n.eye[k],expected[j][k],"factory source formula");Near(n.target[0],x,"factory x");Near(n.target[2],z,"factory z");Near(n.factoryWidth,w,"factory width");Near(n.factoryDepth,d,"factory depth");}
  }
  Near(OriginalCaptureCatalog.FactoryTargetY(28.125f),9,"height cap");Near(OriginalCaptureCatalog.FactoryTargetY(5),1.6,"height factor");Near(OriginalCaptureCatalog.FactoryTargetY(-1),0,"height lower bound");
  Check(c.all.Count(x=>x.sourceStatus=="source-formula")==10,"recovered park/market source formulas");
  Check(c.all.Concat(c.compare).Select((j,i)=>OriginalCaptureCatalog.FileName(i,j)).Distinct().Count()==385,"unique output filenames");
  Check(!OriginalCaptureCatalog.Safe("../bad")&&!OriginalCaptureCatalog.Safe("x/y"),"path safety");
  Console.WriteLine("WORLD159_U15_CAPTURE_QA_PASS 85 exact world + 138 recovered source jobs; 162 exact comparison jobs; 128 factory target-height gates");
 }
}
