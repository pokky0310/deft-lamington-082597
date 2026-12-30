using System;
namespace World159.U19 {
    // Timed playback of recorded source poses only. No synthesized reverse transition.
    public sealed class World159PreviewClock {
        public string Track {get;private set;}="land";
        public float Time {get;private set;}
        public float Duration {get;private set;}
        public bool Playing {get;private set;}
        public void Select(string track,float duration,bool play=true) {
            if(string.IsNullOrEmpty(track)||float.IsNaN(duration)||float.IsInfinity(duration)||duration<0)throw new ArgumentException("Invalid source preview track");
            Track=track;Duration=duration;Time=0;Playing=play&&duration>0;
        }
        public void Toggle() {
            if(Duration<=0)return;
            if(Time>=Duration){Time=0;Playing=true;}else Playing=!Playing;
        }
        public bool Advance(float dt) {
            if(!Playing||float.IsNaN(dt)||float.IsInfinity(dt)||dt<=0)return false;
            float before=Time;Time=Math.Min(Duration,Time+dt);
            if(Time>=Duration)Playing=false;
            return Time!=before;
        }
        public void Seek(float fraction) {
            if(float.IsNaN(fraction)||float.IsInfinity(fraction))return;
            Time=Duration*Math.Max(0,Math.Min(1,fraction));Playing=false;
        }
    }
}
