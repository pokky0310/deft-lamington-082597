using System;
namespace World159.U16 {
    // Stage207 source boot photo set, 5-second interval. Never impose a minimum launch time.
    public static class BootRules {
        public const int PhotoCount=8;
        public const double IntervalSeconds=5;
        public static int PhotoIndex(double elapsed) {
            if(double.IsNaN(elapsed)||double.IsInfinity(elapsed)||elapsed<=0)return 0;
            return (int)(Math.Floor(elapsed/IntervalSeconds)%PhotoCount);
        }
        public static int Percent(float sceneProgress,bool loaded,bool playable) {
            if(playable)return 100;
            if(loaded)return 90;
            if(float.IsNaN(sceneProgress)||sceneProgress<0)return 0;
            return (int)(Math.Min(.9f,sceneProgress)*100);
        }
    }
}
