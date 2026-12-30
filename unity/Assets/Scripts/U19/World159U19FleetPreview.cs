using System;
using UnityEngine;
using World159.U11;
namespace World159.U19 {
    // An isolated garage-only display; never replaces the driver's actual land model or physics.
    // The request is polled and stale completions discarded. Only one preview is instantiated.
    public sealed class World159U19FleetPreview {
        readonly World159PreviewClock clock=new World159PreviewClock();
        ResourceRequest request;
        GameObject preview,land;
        World159U11ModeRig rig;
        Transform root;
        string requestedId;
        bool restoreLand,opening;
        float orbit,landMinimum;
        public bool Open=>opening||preview!=null;
        public bool Loading=>opening;
        public bool Ready=>rig!=null&&rig.PreviewReady;
        public string Error{get;private set;}="";
        public string Track=>clock.Track;
        public float Time=>clock.Time;
        public float Duration=>clock.Duration;
        public bool Playing=>clock.Playing;
        public bool Partial=>Ready&&!rig.CompleteVisualCoverage;
        public bool HasTrack(string mode)=>Ready&&rig.HasTrack(mode);
        public bool Begin(string id,GameObject model,Transform parent,float sourceLandMinimum){
            if(Open||request!=null||!model||!parent||string.IsNullOrWhiteSpace(id))return false;
            Error="";requestedId=id;land=model;root=parent;opening=true;orbit=32;landMinimum=sourceLandMinimum;
            request=Resources.LoadAsync<GameObject>("World159/U19/ModeFleet/"+id);
            return true;
        }
        public void Poll(Action<GameObject> paint){
            if(request==null||!request.isDone)return;
            var asset=request.asset as GameObject;request=null;
            if(!opening)return; // cancellation cannot revive a preview
            opening=false;
            GameObject candidate=null;
            try{
                if(!asset||!land||!root)throw new InvalidOperationException("検証済みの変形データがありません");
                candidate=UnityEngine.Object.Instantiate(asset,root,false);
                candidate.SetActive(false);
                var component=candidate.GetComponent<World159U11ModeRig>();
                if(!component)throw new InvalidOperationException("元データ照合部品がありません");
                component.Initialize();
                if(!component.PreviewReady||component.VehicleId!=requestedId)throw new InvalidOperationException("元データとの照合に失敗");
                component.VerifySample("land",0);
                // same physical receiving-deck root, independent of U10/U07 land-model origin.
                candidate.transform.localPosition=land.transform.localPosition+Vector3.up*(landMinimum-component.LandMinimum);
                candidate.transform.localRotation=Quaternion.identity;
                candidate.transform.localScale=Vector3.one;
                paint?.Invoke(candidate);
                clock.Select("land",component.Duration("land"),false);
                restoreLand=land.activeSelf;
                preview=candidate;rig=component;land.SetActive(false);
                candidate.SetActive(true);candidate=null;
            }catch(Exception e){
                if(candidate)UnityEngine.Object.Destroy(candidate);
                Error="変形プレビューを開けません";
                Debug.LogWarning("WORLD159 U19 preview "+requestedId+": "+e.Message);
                Close();
            }
        }
        public void Select(string mode){
            if(!HasTrack(mode))return;
            // Every source track starts from an independent source reset. No interpolated cross-mode poses.
            clock.Select(mode,rig.Duration(mode));rig.Apply(mode,0);
        }
        public void Tick(float dt){if(Ready&&clock.Advance(dt))rig.Apply(clock.Track,clock.Time);}
        public void Toggle(){
            if(!Ready)return;float before=clock.Time;clock.Toggle();if(clock.Time!=before)rig.Apply(clock.Track,clock.Time);
        }
        public void Seek(float fraction){if(Ready){clock.Seek(fraction);rig.Apply(clock.Track,clock.Time);}}
        public void Orbit(float degrees){orbit=Mathf.Repeat(orbit+degrees,360);}
        public bool CameraPose(Camera cam,float length,float width){
            if(!Open||!cam||!root)return false;
            Vector3 target=root.position+Vector3.up*.85f;
            // Base dimensions preserve the existing source scale; enough distance for expanded forms.
            float r=Mathf.Clamp(Mathf.Max(length,width)*1.9f,7.5f,18f);
            Vector3 offset=Quaternion.Euler(0,orbit,0)*Vector3.forward*r+Vector3.up*(r*.26f);
            cam.transform.position=target+offset;cam.transform.LookAt(target);return true;
        }
        public void Close(){
            opening=false;
            if(preview){
                preview.SetActive(false);UnityEngine.Object.Destroy(preview);
                if(land)land.SetActive(restoreLand);
            }
            preview=null;rig=null;land=null;root=null;requestedId=null;
            // ResourceRequest cannot be cancelled. Poll discards it without instantiation.
        }
    }
}
