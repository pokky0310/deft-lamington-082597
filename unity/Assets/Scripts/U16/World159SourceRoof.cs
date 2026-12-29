using System;
using System.Collections.Generic;
using UnityEngine;
using World159.U04;
namespace World159.U16 {
 [Serializable] public sealed class RoofRow {public string id;public bool eligible;public string[] closedRear;}
 [Serializable] public sealed class RoofCatalog {public string schema,sourceHash;public RoofRow[] cars;}
 // Only the exact legacy roof nodes actually visible in the original car may be controlled.
 [DefaultExecutionOrder(90)]
 public sealed class World159SourceRoof : MonoBehaviour {
  public World159U04GaragePlayer player;
  readonly Dictionary<string,RoofRow> rows=new Dictionary<string,RoofRow>();
  GameObject model;Transform panel;Vector3 basePosition;Quaternion baseRotation;Part roofPart;readonly List<Part> rear=new List<Part>();
  bool open,ready;double progress;public bool Ready=>ready&&model&&panel;
  public string Status{get;private set;}="";
  sealed class Slot {public Renderer renderer;public int index,property;public Color original;}
  sealed class Part {
   public Transform node;public bool active;public readonly List<Slot> slots=new List<Slot>();
  }
  readonly MaterialPropertyBlock block=new MaterialPropertyBlock();
  public void Initialize(World159U04GaragePlayer p){
   player=p;var a=Resources.Load<TextAsset>("World159/U16/roof-catalog");if(!a)return;
   try{var d=JsonUtility.FromJson<RoofCatalog>(a.text);
    if(d==null||d.schema!="W159_U16_ROOF_1"||d.sourceHash!="e1fb33e76d75ce7ba2bf41104de4fa77877edb84bfa6a2435ef16e1356d912a4"||d.cars?.Length!=27)return;
    int count=0;foreach(var r in d.cars){if(r==null||string.IsNullOrEmpty(r.id)||r.closedRear==null||rows.ContainsKey(r.id)){rows.Clear();return;}rows.Add(r.id,r);if(r.eligible)count++;}
    if(count!=19)rows.Clear();
   }catch(Exception e){Debug.LogWarning("WORLD159 roof catalog: "+e.Message);rows.Clear();}
   finally{Resources.UnloadAsset(a);}
  }
  Part MakePart(Transform node){
   var part=new Part{node=node,active=node.gameObject.activeSelf};
   foreach(var r in node.GetComponentsInChildren<Renderer>(true)){
    var materials=r.sharedMaterials;for(int i=0;i<materials.Length;i++){var m=materials[i];if(!m||m.renderQueue<3000&&m.GetTag("RenderType",false,"")!="Transparent")continue;
     foreach(string key in new[]{"_BaseColor","_Color","baseColorFactor","_BaseColorFactor"}){int id=Shader.PropertyToID(key);if(!m.HasProperty(id))continue;
      block.Clear();r.GetPropertyBlock(block,i);Color c=block.HasColor(id)?block.GetColor(id):m.GetColor(id);
      part.slots.Add(new Slot{renderer=r,index=i,property=id,original=c});break;
     }
    }
   }return part;
  }
  void Refresh(){
   GameObject next=player&&player.parking?player.parking.ActiveModel:null;
   if(next==model)return;Restore();model=next;ready=false;if(!model||!rows.TryGetValue(player.parking.ActiveVehicleId,out var row)||!row.eligible)return;
   var b=model.GetComponent<World159SourceBindings>();if(!b||b.entries==null)return;
   Transform Find(string name){Transform t=null;foreach(var e in b.entries)if(e!=null&&e.originalName==name){if(t||!e.node)return null;t=e.node;}return t;}
   var node=Find("FullOpenRoadsterRoof");var mesh=Find("BodyRoofPanel");if(!node||!mesh||!mesh.IsChildOf(node)||!node.gameObject.activeSelf||node.GetComponentsInChildren<Renderer>(true).Length==0)return;
   var parts=new List<Part>();foreach(string name in row.closedRear){if(name.Contains("Windshield")||name.Contains("FrontGlass")||name.Contains("Wipers"))return;var t=Find(name);if(!t||!t.gameObject.activeSelf||t.GetComponentsInChildren<Renderer>(true).Length==0)return;parts.Add(MakePart(t));}
   roofPart=MakePart(node);panel=node;basePosition=node.localPosition;baseRotation=node.localRotation;rear.AddRange(parts);ready=true;
   Pose(progress);Debug.Log("WORLD159 U16 exact legacy roof bound: "+row.id+" / rear "+rear.Count);
  }
  void SetPart(Part part,double fade,bool visible){
   if(part==null||!part.node)return;
   foreach(var slot in part.slots){if(!slot.renderer)continue;block.Clear();slot.renderer.GetPropertyBlock(block,slot.index);
    Color color=block.HasColor(slot.property)?block.GetColor(slot.property):slot.original;color.a=slot.original.a*(float)(1-fade);
    block.SetColor(slot.property,color);slot.renderer.SetPropertyBlock(block,slot.index);
   }
   bool active=part.active&&visible;if(part.node.gameObject.activeSelf!=active)part.node.gameObject.SetActive(active);
  }
  void Pose(double t){
   if(!Ready)return;float p=(float)RoofRules.Ease(t);double fade=RoofRules.PanelFade(p),rearFade=RoofRules.RearFade(p);
   // Source Hz: position (0,.1P,-1.92P) and rotation -0.1P rad. Mirror Z once,
   // express movements in the car root frame even if the importer rotated the GLB wrapper.
   panel.localPosition=basePosition+panel.parent.InverseTransformVector(model.transform.TransformVector(new Vector3(0,.1f*p,1.92f*p)));
   panel.localRotation=Quaternion.AngleAxis(.1f*p*Mathf.Rad2Deg,panel.parent.InverseTransformDirection(model.transform.right))*baseRotation;
   SetPart(roofPart,fade,fade<.998);foreach(var part in rear)SetPart(part,rearFade,1-rearFade>.003);
  }
  public bool Toggle(){
   Refresh();if(!Ready){Status="元の可動ルーフ部品がこの車種にはありません";return false;}
   if(!player.driver||!player.driver.Mounted||player.driver.Transferring||!player.driver.LandDriving){Status="ルーフ切替は陸上モードのみ";return false;}
   open=!open;Status=open?"後部の白い斜めフレームも開放 → フルオープン":"ルーフを展開 → クーペに戻る";return true;
  }
  void LateUpdate(){
   Refresh();if(!Ready||!player.driver||!player.driver.Mounted||player.settings&&player.settings.ModalFreeze)return;
   if(player.driver&&!player.driver.LandDriving)open=false;
   double next=RoofRules.Step(progress,open,Time.unscaledDeltaTime);
   if(next!=progress){progress=next;Pose(progress);}
  }
  public void ResetClosed(){open=false;progress=0;Pose(0);}
  void Restore(){if(Ready)Pose(0);ready=false;panel=null;roofPart=null;rear.Clear();}
  void OnDestroy(){Restore();}
 }
}
