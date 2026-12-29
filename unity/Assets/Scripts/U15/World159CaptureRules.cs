using System;
using System.Collections.Generic;
namespace World159.U15 {
    [Serializable] public sealed class CaptureJob {
        public string area,car,label,view,direction,plot,worldTime,sourceStatus;
        public float[] eye,target,requestedEye;
        public bool blocked,night,underwater,realmDark,factoryAutoHeight;
        public float factoryWidth,factoryDepth;
    }
    [Serializable] public sealed class OriginalCaptureCatalog {
        public string schema,sourceHash,originalError;public CaptureJob[] all,compare;
        public bool Valid(){
            if(schema!="W159_U15_CAPTURE_1"||sourceHash!="e1fb33e76d75ce7ba2bf41104de4fa77877edb84bfa6a2435ef16e1356d912a4"||all==null||all.Length!=223||compare==null||compare.Length!=162)return false;
            var cars=new Dictionary<string,int>();foreach(var j in compare){if(!ValidJob(j)||!Safe(j.car)||j.sourceStatus!="exact")return false;cars.TryGetValue(j.car,out int n);cars[j.car]=n+1;}
            if(cars.Count!=27)return false;foreach(var n in cars.Values)if(n!=6)return false;
            int factory=0;foreach(var j in all){if(!ValidJob(j)||!string.IsNullOrEmpty(j.car))return false;if(j.factoryAutoHeight){if(j.sourceStatus!="native-factory-height"||j.factoryWidth<=0||j.factoryDepth<=0)return false;factory++;}}
            return factory==128;
        }
        static bool Vector(float[] p){if(p==null||p.Length!=3)return false;foreach(float n in p)if(float.IsInfinity(n)||float.IsNaN(n)||Math.Abs(n)>20000)return false;return true;}
        public static bool Safe(string v){if(string.IsNullOrEmpty(v)||v.Length>96)return false;foreach(var c in v)if(!((c>='a'&&c<='z')||(c>='A'&&c<='Z')||(c>='0'&&c<='9')||c=='-'||c=='_'))return false;return true;}
        public static bool ValidJob(CaptureJob j)=>j!=null&&Safe(j.area)&&Safe(j.view)&&Vector(j.eye)&&Vector(j.target);
        public static float FactoryTargetY(float maxY)=>Math.Min(.32f*Math.Max(0,maxY),9f);
        public static string FileName(int index,CaptureJob j)=>index.ToString("D3")+"_"+j.area+"_"+j.view+".png";
    }
}
