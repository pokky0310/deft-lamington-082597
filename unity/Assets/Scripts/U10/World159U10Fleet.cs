using System;
using UnityEngine;
using System.Collections.Generic;
using World159.U04;
using World159.U05;
using World159.U19;
namespace World159.U10 {
    [Serializable] public sealed class FleetCar {
        public string id,label,glbSha,bindingSha;public bool available,parking;public float groundMin,length,width;public int nodeCount,meshCount,triangles;public string[] paintMaterialNames;
    }
    [Serializable] public sealed class FleetData {
        public string schema,sourceSha;public FleetCar[] cars;public string[] palette;
        public static FleetData Load(){var a=Resources.Load<TextAsset>("World159/U10/fleet");if(!a)throw new InvalidOperationException("U10 fleet index missing");var f=JsonUtility.FromJson<FleetData>(a.text);if(f==null||f.schema!="W159_U10_FLEET_1"||f.sourceSha!="e1fb33e76d75ce7ba2bf41104de4fa77877edb84bfa6a2435ef16e1356d912a4"||f.cars.Length!=27||f.palette.Length!=7)throw new InvalidOperationException("Original fleet inventory");return f;}
    }
    [Serializable] public sealed class ParkingPrefs {public string[] slots;public bool follow=true;public string[] paintIds,paintColors;}
    [DefaultExecutionOrder(50)]
    public sealed class World159U10Fleet : MonoBehaviour {
        public World159U04GaragePlayer player;public World159U05Driving driver;
        public GameObject nexus;public Transform shuttle,cradle,topGallery,receivingDeck;
        public bool IsNexus=>activeId=="nexus01";
        public string ActiveVehicleId=>activeId;
        public GameObject ActiveModel=>IsNexus?nexus:activeVisual;
        public bool OpenForVehicle(string id){if(!ready||!Near()||run.Busy||loading||!cars.TryGetValue(id,out var row)||!row.parking)return false;Open();selection=row;catalogPage=Math.Max(0,Array.IndexOf(ids,id)/8);return true;}
        public bool MenuOpen=>menu||loading;
        public bool Following=>run.Busy&&follow&&!player.State.InPassenger&&!player.State.AtHouse;
        public bool CanRide=>run.Status==ParkingStatus.Ready&&!loading&&!preview.Open;
        public bool ShowDeck(int level)=>driver&&driver.Phase==World159U05Driving.DrivePhase.Garage&&Following&&run.Current.deck>=0&&level==(int)run.Current.y;
        public float VehicleWidth=>active!=null?active.width:1.88f;
        public float VehicleLength=>active!=null?active.length:4.55f;
        readonly ParkingRun run=new ParkingRun();
        readonly World159U19FleetPreview preview=new World159U19FleetPreview();
        FleetData data;FleetCar active,selection;string[] ids,slots,draft;string activeId="nexus01";
        Vector3 origin;GameObject activeVisual;bool ready,menu,follow=true,loading,layout;
        int catalogPage,slotIndex;string lastPreviewError="";string status="";float showStatus,refreshDelay=1f;
        ResourceRequest request,displayRequest;string loadId,displayId;
        readonly Dictionary<string,FleetCar> cars=new Dictionary<string,FleetCar>();
        readonly Dictionary<string,GameObject> displays=new Dictionary<string,GameObject>();
        readonly Dictionary<string,string> paints=new Dictionary<string,string>();
        GUIStyle label,button;float styleScale;
        readonly MaterialPropertyBlock paintBlock=new MaterialPropertyBlock();
        const string SaveKey="world159.native.parking.v1";
        void Start(){
            try{
                data=FleetData.Load();var order=new List<string>();foreach(var row in data.cars){cars.Add(row.id,row);if(row.parking)order.Add(row.id);}ids=order.ToArray();if(ids.Length!=26)throw new InvalidOperationException("Original parking catalog");
                active=cars[activeId];selection=active;slots=ParkingRules.Normalize(ids,ParkingRules.Defaults);origin=player.GarageOrigin;
                if(!player||!driver||!nexus||!shuttle||!cradle||!topGallery||!receivingDeck)throw new InvalidOperationException("U10 source mechanism binding incomplete");
                var binding=player.garageRoot.GetComponent<World159SourceBindings>();
                foreach(var entry in binding.entries)if(entry.originalName.StartsWith("B1 static ",StringComparison.Ordinal))displays.Add(entry.originalName.Substring(10),entry.node.gameObject);
                try{var p=JsonUtility.FromJson<ParkingPrefs>(PlayerPrefs.GetString(SaveKey,""));if(p!=null){slots=ParkingRules.Normalize(ids,p.slots);follow=p.follow;if(p.paintIds!=null&&p.paintColors!=null&&p.paintIds.Length==p.paintColors.Length)for(int i=0;i<p.paintIds.Length;i++)if(cars.ContainsKey(p.paintIds[i])&&Array.IndexOf(data.palette,p.paintColors[i])>=0)paints[p.paintIds[i]]=p.paintColors[i];}}catch(Exception){slots=ParkingRules.Normalize(ids,ParkingRules.Defaults);}
                if(paints.TryGetValue(activeId,out var paint))Tint(nexus,active,paint);
                ready=true;RefreshDisplays();
            }catch(Exception e){Debug.LogException(e);ready=false;enabled=false;}
        }
        void Save(){
            var p=new ParkingPrefs{slots=slots,follow=follow,paintIds=new string[paints.Count],paintColors=new string[paints.Count]};int i=0;
            foreach(var a in paints){p.paintIds[i]=a.Key;p.paintColors[i++]=a.Value;}PlayerPrefs.SetString(SaveKey,JsonUtility.ToJson(p));PlayerPrefs.Save();
        }
        Vector3 World(double x,double y,double z)=>origin+new Vector3((float)x,(float)y,(float)-z);
        Quaternion Rotation(double y)=>Quaternion.Euler(0,(float)(-y*Mathf.Rad2Deg),0);
        bool Garage=>ready&&driver.Phase==World159U05Driving.DrivePhase.Garage;
        bool Near(){
            if(!Garage||driver.Mounted)return false;var s=player.State;Vector3 p=player.Feet-origin;
            return ParkingRules.NearTerminal(p.x,p.y,-p.z,true,s.InPassenger,s.AtHouse,s.WalkFloor);
        }
        void Notice(string s){status=s;showStatus=4;}
        void Open(){if(!Near()||run.Busy||loading)return;selection=active;menu=true;layout=false;catalogPage=0;}
        void Close(){preview.Close();menu=false;layout=false;draft=null;}
        void Park(){
            if(!Near()||!menu||!CanRide)return;Vector3 p=player.Feet-origin;if(!ParkingRules.SafeToPark(p.x,-p.z)){Notice("昇降台から通路へ移動してください");return;}
            var plan=ParkingRules.Plan(ids,slots,activeId);if(plan.deck>=0&&!player.EnsureParkingDeck((int)plan.y)){Notice("収納フロア読み込み中。完了後に駐車できます。");return;}if(run.StartPark(plan)){player.State.ParkingState="parking";Close();Notice("納車中");}
        }
        void Retrieve(){
            if(!Near()||!menu||run.Status!=ParkingStatus.Parked||selection==null||!selection.available||!selection.parking)return;
            var plan=ParkingRules.Plan(ids,slots,selection.id);
            if(plan.deck>=0&&!player.EnsureParkingDeck((int)plan.y)){Notice("収納フロア読み込み中。完了後に呼び出してください。");return;}
            if(selection.id==activeId){if(run.StartRetrieve(plan)){Close();Notice("呼び出し中");}return;}
            loadId=selection.id;loading=true;Close();
            if(loadId=="nexus01"){CompleteSelection(null);return;}
            request=Resources.LoadAsync<GameObject>("World159/U10/Fleet/"+loadId);
        }
        void CompleteSelection(GameObject prefab){
            if(loadId==null)return;FleetCar next=cars[loadId];GameObject variant=null;
            if(loadId!="nexus01"){
                if(!prefab){Notice("元の車両アセットが見つかりません");loading=false;loadId=null;return;}
                variant=Instantiate(prefab,driver.car.transform,false);variant.name="Original fleet "+loadId;
                var b=variant.GetComponent<World159SourceBindings>();if(!b||b.entries.Length!=next.nodeCount){Destroy(variant);Notice("元データの照合に失敗しました");loading=false;loadId=null;return;}
                variant.transform.localPosition=Vector3.up*(-.69f-next.groundMin);
                if(paints.TryGetValue(loadId,out var color))Tint(variant,next,color);
            }
            if(activeVisual){activeVisual.SetActive(false);Destroy(activeVisual);}
            activeVisual=variant;nexus.SetActive(loadId=="nexus01");activeId=loadId;active=next;loadId=null;loading=false;
            if(run.StartRetrieve(ParkingRules.Plan(ids,slots,activeId)))Notice("呼び出し中");
            RefreshDisplays();
        }
        void SetPose(){
            var p=run.Pose;double contact=run.Current.favorite&&run.Clock>=17?.3:.165;
            // A stable native driver root remains 0.69m above ground for non-Nexus vehicles.
            double baseY=IsNexus?-active.groundMin:.69;
            driver.car.transform.SetPositionAndRotation(World(p.x,p.y+contact+baseY,p.z),Rotation(p.yaw));
            shuttle.position=World(p.x,p.y+.1,p.z);cradle.position=World(0,ParkingRules.Cradle(run.Current,p,run.Clock),0);
        }
        void SetIdleMechanism(){shuttle.position=World(0,.1,0);cradle.position=World(0,0,0);}
        void FinishRetrieve(){
            driver.ResetGaragePose();driver.car.SetActive(true);SetIdleMechanism();RefreshDisplays();Notice("受け渡しデッキに到着");
        }
        void TickDisplay(){
            if(displayRequest!=null&&displayRequest.isDone){
                var prefab=displayRequest.asset as GameObject;string id=displayId;displayRequest=null;displayId=null;
                if(prefab&&Array.IndexOf(slots,id)>=0&&id!=activeId&&!displays.ContainsKey(id)){
                    var go=Instantiate(prefab,topGallery,false);var b=go.GetComponent<World159SourceBindings>();
                    if(b&&b.entries.Length==cars[id].nodeCount){displays[id]=go;RefreshDisplays();}else Destroy(go);
                }
            }
            if(displayRequest==null&&Garage&&!player.State.AtHouse&&!driver.Mounted&&!Following&&refreshDelay<=0){
                foreach(string id in slots)if(id!=null&&id!=activeId&&!displays.ContainsKey(id)){
                    displayId=id;displayRequest=Resources.LoadAsync<GameObject>("World159/U10/Fleet/"+id);break;
                }
                refreshDelay=.4f;
            }
        }
        void RefreshDisplays(){
            foreach(var d in displays){
                string id=d.Key;var go=d.Value;if(!go)continue;bool show=Array.IndexOf(slots,id)>=0&&id!=activeId;
                go.SetActive(show);if(!show)continue;var plan=ParkingRules.Plan(ids,slots,id);
                go.transform.SetPositionAndRotation(World(plan.x,.155-cars[id].groundMin,plan.z),Rotation(plan.yaw));
                if(paints.TryGetValue(id,out var c))Tint(go,cars[id],c);
            }
        }
        void Update(){
            if(!ready)return;float dt=Mathf.Min(.1f,Time.deltaTime);showStatus=Mathf.Max(0,showStatus-dt);refreshDelay-=dt;
            if(request!=null&&request.isDone){var prefab=request.asset as GameObject;request=null;CompleteSelection(prefab);}
            TickDisplay();
            if(!Garage){Close();preview.Poll(null);return;}
            if(preview.Open&&(!Near()||run.Busy||loading))preview.Close();
            preview.Poll(obj=>{if(paints.TryGetValue(activeId,out var color))Tint(obj,active,color);});
            if(!string.IsNullOrEmpty(preview.Error)&&preview.Error!=lastPreviewError){lastPreviewError=preview.Error;Notice(preview.Error);}
            if(preview.Open)preview.Tick(dt);
            if(menu&&!Near())Close();
            if(Input.GetKeyDown(KeyCode.T)&&!loading&&!run.Busy){if(menu)Close();else Open();}
            if(Input.GetKeyDown(KeyCode.Escape)&&menu)Close();
            if(run.Busy){var prev=run.Status;run.Tick(dt);if(prev==ParkingStatus.Retrieving&&run.Status==ParkingStatus.Ready)FinishRetrieve();else SetPose();}
            else if(run.Status==ParkingStatus.Parked)SetPose();
            var s=player.State;s.ParkingState=run.Status==ParkingStatus.Ready?"ready":run.Status==ParkingStatus.Parking?"parking":run.Status==ParkingStatus.Parked?"parked":"retrieving";
            bool level=run.Status==ParkingStatus.Ready||Math.Abs(run.Pose.y-s.WalkFloor)<.5;
            bool visible=Following||!s.AtHouse&&level&&!s.InPassenger;
            if(driver.car.activeSelf!=visible)driver.car.SetActive(visible);
            bool below=Following&&run.Pose.y<-.5;
            if(topGallery.gameObject.activeSelf==below)topGallery.gameObject.SetActive(!below);
            if(receivingDeck.gameObject.activeSelf==below)receivingDeck.gameObject.SetActive(!below);
        }
        public bool CameraPose(Camera view){
            if(preview.CameraPose(view,VehicleLength,VehicleWidth))return true;
            if(!Following||!view)return false;Vector3 target=driver.car.transform.position+Vector3.up*.8f;
            var direction=Quaternion.Euler(0,33,0)*Vector3.forward;view.transform.position=target+direction*7+Vector3.up*2.2f;view.transform.LookAt(target);return true;
        }
        void Tint(GameObject obj,FleetCar car,string hex){
            if(!obj||!ColorUtility.TryParseHtmlString(hex,out var c))return;
            foreach(var r in obj.GetComponentsInChildren<Renderer>(true)){
                var materials=r.sharedMaterials;for(int i=0;i<materials.Length;i++){var m=materials[i];if(!m)continue;string name=m.name;
                    if(Array.IndexOf(car.paintMaterialNames,name)<0&&!(car.id=="concept"&&name.Contains("Paint 1 Carmine")))continue;
                    r.GetPropertyBlock(paintBlock,i);if(m.HasProperty("_BaseColor"))paintBlock.SetColor("_BaseColor",c);if(m.HasProperty("_Color"))paintBlock.SetColor("_Color",c);r.SetPropertyBlock(paintBlock,i);paintBlock.Clear();
                }
            }
        }
        void Paint(int i){
            if(!CanRide||i<0||i>=data.palette.Length)return;if(active.paintMaterialNames.Length==0){Notice("この車種の塗装部品は移植確認待ちです");return;}
            string c=data.palette[i];paints[activeId]=c;Tint(IsNexus?nexus:activeVisual,active,c);Save();
        }
        void AssignSlot(string id){
            if(!layout||draft==null)return;int before=Array.IndexOf(draft,id);if(before>=0&&before!=slotIndex)draft[before]=draft[slotIndex];draft[slotIndex]=id;
        }
        void ApplyLayout(){
            if(!Near()||draft==null)return;var next=ParkingRules.Normalize(ids,draft);
            if(run.Status==ParkingStatus.Parked&&!ParkingRules.SameBay(ids,activeId,slots,next)){Notice("現在の車両を先に呼び戻してください");return;}
            slots=next;Save();layout=false;draft=null;RefreshDisplays();Notice("B1展示配置を保存しました");
        }
        float Scale=>Mathf.Max(.65f,Mathf.Min(Screen.safeArea.width/844,Screen.safeArea.height/390));
        Rect R(float x,float y,float w,float h){var s=Screen.safeArea;float k=Scale;return new Rect(s.x+x*k,Screen.height-s.yMax+y*k,w*k,h*k);}
        Rect Dock=>R(16,64,158,37);
        Rect Skip=>R(16,107,158,37);
        Rect Box=>R(185,35,488,310);
        Rect Action(int i)=>R(202+i*112,276,108,35);
        Rect CloseButton=>R(596,45,62,30);
        Rect Cell(int i)=>R(203+(i%2)*228,103+(i/2)*35,220,31);
        Rect Slot(int i)=>R(202+(i%3)*151,91+(i/3)*42,145,38);
        Rect Page(bool next)=>R(next?600:202,242,60,28);
        Rect FollowButton=>R(202,65,214,30);
        Rect PaintButton(int i)=>R(202+i*63,237,57,28);
        Rect PreviewTop=>R(14,10,816,40);
        Rect PreviewMode(int i)=>R(16+i*132,302,126,37);
        Rect PreviewTool(int i)=>R(16+i*132,345,126,34);
        Rect PreviewClose=>R(708,10,122,40);
        static readonly string[] PreviewModes={"land","air","sea","dive","bike"};
        static readonly string[] PreviewLabels={"陸上","飛行","海上","潜航","バイク"};
        void OpenPreview(){
            if(!CanRide||!Near()||!menu||layout)return;
            lastPreviewError="";
            if(!preview.Begin(activeId,ActiveModel,driver.car.transform,active.groundMin))Notice("プレビュー準備中。もう一度お試しください");
        }
        void DrawPreview(){
            GUI.color=new Color(.035f,.075f,.1f,.93f);GUI.DrawTexture(PreviewTop,Texture2D.whiteTexture);GUI.color=Color.white;
            GUI.Label(R(24,12,675,34),active.label+" / 元データ変形表示（走行不可）",label);Draw(PreviewClose,"閉じる");
            if(preview.Loading){GUI.Label(R(22,55,790,30),"照合済みアセットを読み込み中…",label);return;}
            if(!preview.Ready)return;
            if(preview.Partial)GUI.Label(R(22,55,790,30),"一部の形状・材質変化は未検証",label);
            for(int i=0;i<PreviewModes.Length;i++)if(preview.HasTrack(PreviewModes[i]))Draw(PreviewMode(i),PreviewLabels[i],preview.Track==PreviewModes[i]);
            Draw(PreviewTool(0),"回転 ◀");Draw(PreviewTool(1),preview.Playing?"一時停止":"再生");Draw(PreviewTool(2),"回転 ▶");
            Draw(PreviewTool(3),"最初");Draw(PreviewTool(4),"最後");
            GUI.Label(R(690,345,138,34),preview.Time.ToString("0.0")+" / "+preview.Duration.ToString("0.0")+" 秒",label);
        }
        bool ConsumePreview(Vector2 p){
            if(PreviewClose.Contains(p)){preview.Close();return true;}
            if(!preview.Ready)return true;
            for(int i=0;i<PreviewModes.Length;i++)if(PreviewMode(i).Contains(p)&&preview.HasTrack(PreviewModes[i])){preview.Select(PreviewModes[i]);return true;}
            if(PreviewTool(0).Contains(p))preview.Orbit(-30);
            else if(PreviewTool(1).Contains(p))preview.Toggle();
            else if(PreviewTool(2).Contains(p))preview.Orbit(30);
            else if(PreviewTool(3).Contains(p))preview.Seek(0);
            else if(PreviewTool(4).Contains(p))preview.Seek(1);
            return true;
        }
        public bool Consume(Vector2 p){
            if(!ready||!Garage)return false;
            if(run.Busy){
                if(Skip.Contains(p)&&!player.State.InPassenger){var old=run.Status;run.Finish();if(old==ParkingStatus.Retrieving)FinishRetrieve();else SetPose();return true;}
                return Following;
            }
            if(loading)return true;
            if(preview.Open)return ConsumePreview(p);
            if(!menu){if(Near()&&Dock.Contains(p)){Open();return true;}return false;}
            if(CloseButton.Contains(p)||!Box.Contains(p)){Close();return true;}
            if(layout){
                for(int i=0;i<6;i++)if(Slot(i).Contains(p)){slotIndex=i;return true;}
                if(Action(0).Contains(p)){draft[slotIndex]=null;return true;}
                if(Action(1).Contains(p)){ApplyLayout();return true;}
                if(Action(2).Contains(p)){layout=false;draft=null;return true;}
                if(Action(3).Contains(p)){catalogPage=(catalogPage+1)%Mathf.CeilToInt(ids.Length/4f);return true;}
                for(int i=0;i<4;i++)if(R(202+(i%2)*228,181+(i/2)*36,220,31).Contains(p)){int k=catalogPage*4+i;if(k<ids.Length)AssignSlot(ids[k]);return true;}
                return true;
            }
            if(FollowButton.Contains(p)){follow=!follow;Save();return true;}
            if(run.Status==ParkingStatus.Parked){
                for(int i=0;i<8;i++)if(Cell(i).Contains(p)){int k=catalogPage*8+i;if(k<ids.Length)selection=cars[ids[k]];return true;}
                if(Page(false).Contains(p)){catalogPage=Math.Max(0,catalogPage-1);return true;}
                if(Page(true).Contains(p)){catalogPage=Math.Min(Mathf.CeilToInt(ids.Length/8f)-1,catalogPage+1);return true;}
            }else for(int i=0;i<7;i++)if(PaintButton(i).Contains(p)){Paint(i);return true;}
            if(Action(0).Contains(p)){if(run.Status==ParkingStatus.Ready)Park();else Retrieve();return true;}
            if(Action(1).Contains(p)){draft=(string[])slots.Clone();layout=true;slotIndex=0;catalogPage=0;return true;}
            if(Action(2).Contains(p)&&CanRide){OpenPreview();return true;}
            return true;
        }
        public void HandleMenuInput(){
            if(Input.touchCount>0){for(int i=0;i<Input.touchCount;i++){var t=Input.GetTouch(i);if(t.phase==TouchPhase.Began)Consume(new Vector2(t.position.x,Screen.height-t.position.y));}}
            else if(Input.GetMouseButtonDown(0)){var p=Input.mousePosition;Consume(new Vector2(p.x,Screen.height-p.y));}
        }
        void Draw(Rect r,string text,bool selected=false){GUI.color=selected?new Color(.19f,.48f,.47f,.98f):new Color(.09f,.17f,.21f,.94f);GUI.DrawTexture(r,Texture2D.whiteTexture);GUI.color=Color.white;GUI.Label(r,text,button);}
        void OnDestroy(){preview.Close();}
        void OnGUI(){if(Event.current.type!=EventType.Repaint)return;
            if(!ready||!Garage||player&&player.settings&&player.settings.SuppressGameHud)return;float k=Scale;if(label==null||Mathf.Abs(k-styleScale)>.01f){styleScale=k;label=new GUIStyle(GUI.skin.label){fontSize=Mathf.RoundToInt(14*k),normal={textColor=Color.white}};button=new GUIStyle(label){alignment=TextAnchor.MiddleCenter,clipping=TextClipping.Clip};}
            if(preview.Open){DrawPreview();return;}
            if(run.Busy){Draw(Dock,(run.Status==ParkingStatus.Parking?"納車 ":"呼出 ")+Mathf.RoundToInt((float)(run.Status==ParkingStatus.Parking?run.Clock:20-run.Clock)*5)+"%");if(!player.State.InPassenger)Draw(Skip,"スキップ");}
            else if(Near()&&!menu&&!loading)Draw(Dock,"駐車端末");
            if(loading)Draw(Dock,"車両を読み込み中");
            if(showStatus>0)GUI.Label(R(184,5,490,30),status,label);
            if(!menu)return;
            GUI.color=new Color(.035f,.075f,.1f,.98f);GUI.DrawTexture(Box,Texture2D.whiteTexture);GUI.color=Color.white;
            GUI.Label(R(202,42,385,35),layout?"B1展示配置 (最大6台)":"AUTO PARKING / "+(run.Status==ParkingStatus.Parked?ParkingRules.Plan(ids,slots,activeId).number:"B1"),label);Draw(CloseButton,"閉じる");
            if(layout){
                for(int i=0;i<6;i++)Draw(Slot(i),(i+1)+"  "+(draft[i]==null?"空き":cars[draft[i]].label),slotIndex==i);
                for(int i=0;i<4;i++){int j=catalogPage*4+i;if(j<ids.Length)Draw(R(202+(i%2)*228,181+(i/2)*36,220,31),cars[ids[j]].label);}
                Draw(Action(0),"収納へ");Draw(Action(1),"保存");Draw(Action(2),"取消");Draw(Action(3),"次へ");return;
            }
            Draw(FollowButton,follow?"納車を自動追従 ON":"納車を自動追従 OFF",follow);
            if(run.Status==ParkingStatus.Parked){
                for(int i=0;i<8;i++){int j=catalogPage*8+i;if(j<ids.Length){var row=cars[ids[j]];Draw(Cell(i),row.label+" / "+ParkingRules.Plan(ids,slots,row.id).number,row==selection);}}
                Draw(Page(false),"前へ");Draw(Page(true),"次へ");GUI.Label(R(330,244,230,24),(catalogPage+1)+" / "+Mathf.CeilToInt(ids.Length/8f),label);
                Draw(Action(0),"呼び出す");
            }else{
                GUI.Label(R(202,117,410,50),active.label+" / "+ParkingRules.Plan(ids,slots,activeId).number,label);
                GUI.Label(R(202,194,410,34),"車体カラー",label);for(int i=0;i<7;i++){ColorUtility.TryParseHtmlString(data.palette[i],out var c);GUI.color=c;GUI.DrawTexture(PaintButton(i),Texture2D.whiteTexture);GUI.color=Color.white;}
                Draw(Action(0),"駐車する");
            }
            Draw(Action(1),"B1展示設定");
            if(CanRide)Draw(Action(2),"変形を見る");
        }
    }
}

