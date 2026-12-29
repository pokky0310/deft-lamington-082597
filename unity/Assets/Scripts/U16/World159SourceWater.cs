using System;
using System.Collections.Generic;
using System.Security.Cryptography;
using UnityEngine;
using UnityEngine.SceneManagement;
namespace World159.U16 {
 [Serializable] public sealed class SourceWaterRow {public string name,path,sourceRoot,sourceMaterial;public bool sea,requiresMask;public int vertices;public float[] minimum,maximum,position;}
 [Serializable] public sealed class WaterCatalog {public string schema,sourceHash;public SourceWaterRow[] surfaces;public int[] shoreline;public float[] horizon;}
 [Serializable] public sealed class CoastInfo {public string sha256;public int width,height;}
 public sealed class World159SourceWater : MonoBehaviour {
  const string Root="World159/U16/";
  WaterCatalog catalog;Shader shader;Texture2D shore,coast;bool seaAttempted;
  readonly Dictionary<string,SourceWaterRow> byName=new Dictionary<string,SourceWaterRow>(StringComparer.Ordinal);
  sealed class Bound {public Renderer renderer;public Material old,material;}
  readonly Dictionary<int,List<Bound>> bound=new Dictionary<int,List<Bound>>();
  public bool Ready=>catalog!=null&&shader&&shader.isSupported;
  public int BoundCount{get{int n=0;foreach(var l in bound.Values)n+=l.Count;return n;}}
  public bool SeaReady=>coast;
  static string Hash(byte[] b){using(var h=SHA256.Create())return BitConverter.ToString(h.ComputeHash(b)).Replace("-","").ToLowerInvariant();}
  public void Initialize(){
   if(catalog!=null)return;
   try{
    var asset=Resources.Load<TextAsset>(Root+"surface-catalog");
    shader=Resources.Load<Shader>(Root+"SourceWater");if(!asset||!shader||!shader.isSupported)return;
    var d=JsonUtility.FromJson<WaterCatalog>(asset.text);Resources.UnloadAsset(asset);
    if(d==null||d.schema!="W159_U16_WATER_1"||d.sourceHash!="e1fb33e76d75ce7ba2bf41104de4fa77877edb84bfa6a2435ef16e1356d912a4"||d.surfaces?.Length!=9||d.shoreline?.Length!=256||d.horizon?.Length!=3)return;
    foreach(var row in d.surfaces){if(row==null||string.IsNullOrEmpty(row.name)||row.minimum?.Length!=3||row.maximum?.Length!=3||row.sourceMaterial!=(row.sea?"world63-water-sea":"world63-water-inland")||byName.ContainsKey(row.name))return;byName.Add(row.name,row);}
    var pixels=new Color32[256];for(int i=0;i<256;i++){if(d.shoreline[i]<0||d.shoreline[i]>255)return;pixels[i]=new Color32((byte)d.shoreline[i],0,0,255);}
    shore=new Texture2D(256,1,TextureFormat.RGBA32,false,true){wrapMode=TextureWrapMode.Clamp,filterMode=FilterMode.Point};shore.SetPixels32(pixels);shore.Apply(false,true);
    catalog=d;Configure("medium",false);
    SceneManager.sceneLoaded+=SceneLoaded;SceneManager.sceneUnloaded+=SceneUnloaded;
    for(int i=0;i<SceneManager.sceneCount;i++)Register(SceneManager.GetSceneAt(i));
   }catch(Exception e){Debug.LogWarning("WORLD159 U16 water setup: "+e.Message);catalog=null;}
  }
  void LoadCoast(){
   var a=Resources.Load<TextAsset>(Root+"coast-water");var info=Resources.Load<TextAsset>(Root+"coast-info");
   try{if(!a||!info)return;var meta=JsonUtility.FromJson<CoastInfo>(info.text);var bytes=a.bytes;
    if(meta==null||Hash(bytes)!=meta.sha256)return;
    coast=new Texture2D(2,2,TextureFormat.RGBA32,true,true){wrapMode=TextureWrapMode.Repeat,filterMode=FilterMode.Trilinear};
    if(!coast.LoadImage(bytes,true)||coast.width!=meta.width||coast.height!=meta.height){Destroy(coast);coast=null;}
   }catch(Exception e){Debug.LogWarning("Original coast texture not staged: "+e.Message);if(coast)Destroy(coast);coast=null;}
   finally{if(a)Resources.UnloadAsset(a);if(info)Resources.UnloadAsset(info);}
  }
  public void Configure(string q,bool high){Shader.SetGlobalFloat("_World159Phase4Wave",WaterRules.Wave(q));Shader.SetGlobalFloat("_World159WaterHigh",high?1:0);}
  void SceneLoaded(Scene scene,LoadSceneMode mode)=>Register(scene);
  static float[] ArrayOf(Vector3 v)=>new[]{v.x,v.y,v.z};
  static bool Mask(Material m,out Texture tex,out float cutoff,out Vector2 scale,out Vector2 offset){
   tex=null;cutoff=0;scale=Vector2.one;offset=Vector2.zero;bool cut=m.renderQueue>=2450&&m.renderQueue<3000||m.IsKeywordEnabled("_ALPHATEST_ON")||m.IsKeywordEnabled("ALPHATEST_ON")||m.GetTag("RenderType",false,"")=="TransparentCutout";
   if(!cut)return false;
   foreach(string n in new[]{"_BaseMap","_MainTex","baseColorTexture","_BaseColorTexture"})if(m.HasProperty(n)){var t=m.GetTexture(n);if(t&&t.width>2&&t.height>2){tex=t;scale=m.GetTextureScale(n);offset=m.GetTextureOffset(n);break;}}
   foreach(string n in new[]{"_Cutoff","alphaCutoff","_AlphaCutoff"})if(m.HasProperty(n)){cutoff=m.GetFloat(n);if(cutoff>0&&cutoff<=1)break;}
   return tex&&cutoff>0&&cutoff<=1;
  }
  void Register(Scene scene){
   if(!Ready||!scene.isLoaded||bound.ContainsKey(scene.handle))return;
   var list=new List<Bound>();var seen=new HashSet<string>();bound.Add(scene.handle,list);
   foreach(var root in scene.GetRootGameObjects())foreach(var bindings in root.GetComponentsInChildren<World159SourceBindings>(true)){
    foreach(var entry in bindings.entries??Array.Empty<World159SourceBindings.Entry>()){
     if(entry==null||!entry.node||string.IsNullOrEmpty(entry.originalName)||!byName.TryGetValue(entry.originalName,out var row)||seen.Contains(row.name))continue;
     if(row.sea&&!seaAttempted){seaAttempted=true;LoadCoast();}if(row.sea&&!coast)continue;
     var renderers=entry.node.GetComponentsInChildren<MeshRenderer>(true);if(renderers.Length!=1)continue;
     var r=renderers[0];var b=r.bounds;var mats=r.sharedMaterials;
     if(mats.Length!=1||!mats[0]||!WaterRules.Match(row.minimum,row.maximum,ArrayOf(b.min),ArrayOf(b.max)))continue;
     bool hasMask=Mask(mats[0],out var mask,out float cutoff,out var maskScale,out var maskOffset);
     if((row.requiresMask||mats[0].renderQueue>=2450&&mats[0].renderQueue<3000)&&!hasMask){Debug.LogWarning("WORLD159 U16 preserved original mask: "+row.name);continue;}
     if(mats[0].renderQueue>=3000)continue;
     var material=new Material(shader){name="Original water formula "+row.name};material.SetFloat("_Sea",row.sea?1:0);
     material.SetTexture("_ShoreTex",shore);material.SetVector("_Horizon",new Vector4(catalog.horizon[0],catalog.horizon[1],catalog.horizon[2],0));
     if(coast)material.SetTexture("_CoastTex",coast);
     if(hasMask){material.SetTexture("_SourceMask",mask);material.SetTextureScale("_SourceMask",maskScale);material.SetTextureOffset("_SourceMask",maskOffset);material.SetFloat("_Cutoff",cutoff);material.renderQueue=2450;}
     list.Add(new Bound{renderer=r,old=mats[0],material=material});r.sharedMaterial=material;seen.Add(row.name);
    }
   }
   if(list.Count>0)Debug.Log("WORLD159 U16 native source water bound "+list.Count+" of 9 source surfaces in "+scene.name);
  }
  void SceneUnloaded(Scene scene){if(!bound.TryGetValue(scene.handle,out var list))return;Release(list);bound.Remove(scene.handle);}
  void Release(List<Bound> list){foreach(var b in list){if(b.renderer)b.renderer.sharedMaterial=b.old;if(b.material)Destroy(b.material);}}
  void OnDestroy(){SceneManager.sceneLoaded-=SceneLoaded;SceneManager.sceneUnloaded-=SceneUnloaded;foreach(var list in bound.Values)Release(list);bound.Clear();if(shore)Destroy(shore);if(coast)Destroy(coast);}
 }
}
