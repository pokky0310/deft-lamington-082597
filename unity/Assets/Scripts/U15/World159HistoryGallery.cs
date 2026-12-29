using System;
using System.Collections.Generic;
using System.Security.Cryptography;
using UnityEngine;
namespace World159.U15 {
    [Serializable] public sealed class HistorySlide {
        public string id,world,title,description,sourceKind,sourceSha,pngSha;public int width,height;
    }
    [Serializable] public sealed class HistoryCatalog {
        public string schema,htmlSha;public HistorySlide[] slides,boot;
        public bool Valid(){
            if(schema!="W159_U15_HISTORY_1"||htmlSha!="0486d478bb8c1bb72651fd2d7c1e74ac0be26cdf7cf2dadb8900c663ec60e86d"||slides==null||slides.Length!=34||boot==null||boot.Length!=8)return false;
            var seen=new HashSet<string>();foreach(var r in slides){if(!ValidRow(r)||!seen.Add(r.id))return false;}foreach(var r in boot){if(!ValidRow(r)||!seen.Add(r.id))return false;}return true;
        }
        static bool ValidRow(HistorySlide r)=>r!=null&&!string.IsNullOrEmpty(r.id)&&!string.IsNullOrEmpty(r.world)&&!string.IsNullOrEmpty(r.title)&&r.width>0&&r.width<=4096&&r.height>0&&r.height<=4096&&r.sourceSha?.Length==64&&r.pngSha?.Length==64;
    }
    // Source WORLD118: current/next slide only, click advances, last wraps; no startup photo decoding.
    public sealed class World159HistoryGallery : IDisposable {
        const string Root="World159/U15/History/";
        HistoryCatalog catalog;readonly bool bootMode;HistorySlide[] Rows=>bootMode?catalog?.boot:catalog?.slides;ResourceRequest pending;int pendingIndex=-1,currentIndex=-1,nextIndex=-1,wanted;
        Texture2D current,next;
        bool disposed,open;string error="";
        public bool Ready=>catalog!=null;
        public bool Open=>open;public int Count=>Rows?.Length??0;public int Index=>currentIndex>=0?currentIndex:wanted;
        public string Error=>error;
        public Texture2D Texture=>current;
        public HistorySlide Display=>Ready?Rows[currentIndex>=0?currentIndex:wanted]:null;
        public bool Loading=>open&&currentIndex!=wanted&&string.IsNullOrEmpty(error);
        public World159HistoryGallery(bool useBootPhotos=false){
            bootMode=useBootPhotos;
            var asset=Resources.Load<TextAsset>(Root+"history");
            if(!asset)return;
            try{var data=JsonUtility.FromJson<HistoryCatalog>(asset.text);if(data!=null&&data.Valid())catalog=data;}
            catch(Exception ex){Debug.LogWarning("WORLD159 history catalog: "+ex.Message);}
            finally{Resources.UnloadAsset(asset);}
        }
        public bool Begin(){if(!Ready||disposed)return false;open=true;error="";Schedule();return true;}
        public void Advance(){if(!open||!Ready)return;wanted=(wanted+1)%Count;error="";Schedule();}
        public void Close(){
            open=false;error="";Release(ref current);Release(ref next);currentIndex=nextIndex=-1;
            // A ResourceRequest cannot be cancelled: Tick releases its result if closed.
        }
        static void Release(ref Texture2D t){if(t)UnityEngine.Object.Destroy(t);t=null;}
        void Schedule(){
            if(!open||disposed||!string.IsNullOrEmpty(error))return;
            if(next&&nextIndex==wanted){
                Release(ref current);current=next;currentIndex=nextIndex;next=null;nextIndex=-1;
            }
            if(pending!=null)return;
            int need=currentIndex==wanted?(wanted+1)%Count:wanted;
            if(next&&nextIndex==need)return;
            if(next){Release(ref next);nextIndex=-1;}
            pendingIndex=need;pending=Resources.LoadAsync<TextAsset>(Root+Rows[need].id);
        }
        static string Hash(byte[] bytes){using(var h=SHA256.Create())return BitConverter.ToString(h.ComputeHash(bytes)).Replace("-","").ToLowerInvariant();}
        public void Tick(){
            if(disposed||pending==null||!pending.isDone)return;
            var a=pending.asset as TextAsset;int n=pendingIndex;pending=null;pendingIndex=-1;
            if(!open||n!=wanted&&n!=(wanted+1)%Count){if(a)Resources.UnloadAsset(a);Schedule();return;}
            Texture2D decoded=null;
            try{
                if(!a)throw new InvalidOperationException("元の写真が見つかりません");
                var row=Rows[n];byte[] bytes=a.bytes;
                if(Hash(bytes)!=row.pngSha)throw new InvalidOperationException("写真のチェックサムが異なります");
                decoded=new Texture2D(2,2,TextureFormat.RGBA32,false);
                if(!decoded.LoadImage(bytes,true)||decoded.width!=row.width||decoded.height!=row.height)throw new InvalidOperationException("写真サイズが異なります");
                decoded.name=row.world+" "+row.title;
                if(n==wanted){Release(ref current);current=decoded;currentIndex=n;}
                else {Release(ref next);next=decoded;nextIndex=n;}
                decoded=null;
            }catch(Exception ex){
                if(n==wanted)error=ex.Message;else Debug.LogWarning("WORLD159 history preload: "+ex.Message);
                // Failed speculative preload is not retried each frame; next user action may retry.
                return;
            }finally{
                if(decoded)UnityEngine.Object.Destroy(decoded);if(a)Resources.UnloadAsset(a);
            }
            Schedule();
        }
        public void Dispose(){if(disposed)return;Close();disposed=true;if(pending!=null){var req=pending;req.completed+=_=>{if(req.asset)Resources.UnloadAsset(req.asset);};pending=null;}}
    }
}
