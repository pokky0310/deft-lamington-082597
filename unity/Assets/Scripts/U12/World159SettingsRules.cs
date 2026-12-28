using System;
using System.Collections.Generic;
using System.Globalization;
namespace World159.U12 {
    [Serializable] public sealed class SourceOption { public string value,label; }
    [Serializable] public sealed class SourceControl {
        public string id,sourceId,section,label,sourceLabel,kind,adapter,defaultValue;
        public float min,max,step;public SourceOption[] options;
    }
    [Serializable] public sealed class SourceSettingsCatalog {
        public string schema,sourceSha;public SourceControl[] controls;
        public SourceOption[] layoutTargets;public string[] layoutModes,layoutOrientations;public float[] layoutScale,layoutOpacity;
        public void Validate(){
            if(schema!="W159_U12_SETTINGS_1"||sourceSha!="e1fb33e76d75ce7ba2bf41104de4fa77877edb84bfa6a2435ef16e1356d912a4"||controls==null||controls.Length!=43)throw new ArgumentException("Original settings inventory mismatch");
            var ids=new HashSet<string>(StringComparer.Ordinal);
            foreach(var c in controls){
                if(c==null||string.IsNullOrEmpty(c.id)||string.IsNullOrEmpty(c.label)||string.IsNullOrEmpty(c.section)||!ids.Add(c.id))throw new ArgumentException("Invalid original setting");
                if(c.kind!="action"&&SettingsRules.Normalize(c,c.defaultValue)!=c.defaultValue)throw new ArgumentException("Invalid source default "+c.id);
                if(c.kind=="select"){
                    if(c.options==null||c.options.Length==0)throw new ArgumentException("Missing original options");
                    var values=new HashSet<string>(StringComparer.Ordinal);foreach(var item in c.options)if(item==null||string.IsNullOrEmpty(item.value)||!values.Add(item.value))throw new ArgumentException("Invalid original option "+c.id);
                }
            }
            if(layoutScale==null||layoutScale.Length!=3||layoutOpacity==null||layoutOpacity.Length!=3||layoutScale[0]!=80||layoutScale[1]!=150||layoutScale[2]!=5||layoutOpacity[0]!=35||layoutOpacity[1]!=100||layoutOpacity[2]!=5)throw new ArgumentException("Original layout limits mismatch");
        }
    }
    [Serializable] public sealed class SavedValue { public string id,value; }
    [Serializable] public sealed class LayoutOverride {
        public string key,mode,orientation;public float x,y,scale=1,opacity=1;
        public LayoutOverride Copy()=>new LayoutOverride{key=key,mode=mode,orientation=orientation,x=x,y=y,scale=scale,opacity=opacity};
    }
    public readonly struct LayoutPlacement {public readonly float x,y,scale,opacity;public LayoutPlacement(LayoutOverride r){x=r.x;y=r.y;scale=r.scale;opacity=r.opacity;}}
    [Serializable] public sealed class SettingsSave {public int version=1;public SavedValue[] values;public LayoutOverride[] layout; }
    public static class SettingsRules {
        public static float Clamp(float v,float min,float max)=>Math.Min(max,Math.Max(min,v));
        public static bool Finite(float v)=>!float.IsNaN(v)&&!float.IsInfinity(v);
        public static string Normalize(SourceControl c,string value){
            if(c==null)throw new ArgumentNullException(nameof(c));
            if(c.kind=="action")return "";
            if(c.kind=="bool")return value=="true"?"true":value=="false"?"false":c.defaultValue=="true"?"true":"false";
            if(c.kind=="select"){
                if(c.options!=null)foreach(var x in c.options)if(x!=null&&x.value==value)return value;
                if(c.options!=null)foreach(var x in c.options)if(x!=null&&x.value==c.defaultValue)return c.defaultValue;
                throw new ArgumentException("Invalid original select default "+c.id);
            }
            if(c.kind=="range"){
                if(!Finite(c.min)||!Finite(c.max)||!Finite(c.step)||c.max<c.min||c.step<=0)throw new ArgumentException("Invalid original slider "+c.id);
                if(!float.TryParse(value,NumberStyles.Float,CultureInfo.InvariantCulture,out float x)||!Finite(x)){
                    if(!float.TryParse(c.defaultValue,NumberStyles.Float,CultureInfo.InvariantCulture,out x)||!Finite(x))x=c.min;
                }
                double clamped=Clamp(x,c.min,c.max);
                double tick=Math.Round((clamped-c.min)/c.step,MidpointRounding.AwayFromZero);
                double y=Math.Min(c.max,Math.Max(c.min,c.min+tick*c.step));
                return y.ToString("0.####",CultureInfo.InvariantCulture);
            }
            throw new ArgumentException("Invalid original control kind "+c.kind);
        }
        public static LayoutOverride NormalizeLayout(LayoutOverride r,HashSet<string> keys){
            if(r==null||string.IsNullOrEmpty(r.key)||keys==null||!keys.Contains(r.key)||(r.mode!="walk"&&r.mode!="drive")||(r.orientation!="portrait"&&r.orientation!="landscape"))return null;
            if(!Finite(r.x)||!Finite(r.y)||!Finite(r.scale)||!Finite(r.opacity))return null;
            var c=r.Copy();c.x=Clamp(c.x,0,1);c.y=Clamp(c.y,0,1);
            c.scale=Clamp((float)Math.Round(c.scale*20,MidpointRounding.AwayFromZero)/20,.8f,1.5f);
            c.opacity=Clamp((float)Math.Round(c.opacity*20,MidpointRounding.AwayFromZero)/20,.35f,1);return c;
        }
        public static string LayoutId(string key,string mode,string orientation)=>key+"|"+mode+"|"+orientation;
    }
    public sealed class SettingsModel {
        readonly Dictionary<string,SourceControl> specs=new Dictionary<string,SourceControl>(StringComparer.Ordinal);
        readonly Dictionary<string,string> values=new Dictionary<string,string>(StringComparer.Ordinal);
        readonly Dictionary<(string key,string mode,string orientation),LayoutOverride> layout=new Dictionary<(string,string,string),LayoutOverride>();
        readonly HashSet<string> layoutKeys;
        public SettingsModel(SourceSettingsCatalog catalog,IEnumerable<string> supportedLayoutKeys){
            catalog.Validate();foreach(var r in catalog.controls){specs.Add(r.id,r);if(r.kind!="action")values.Add(r.id,SettingsRules.Normalize(r,r.defaultValue));}
            layoutKeys=new HashSet<string>(supportedLayoutKeys??Array.Empty<string>(),StringComparer.Ordinal);
        }
        public SourceControl Spec(string id)=>specs[id];
        public string Get(string id)=>values.TryGetValue(id,out var s)?s:"";
        public bool Bool(string id)=>Get(id)=="true";
        public float Number(string id)=>float.Parse(Get(id),CultureInfo.InvariantCulture);
        public bool Set(string id,string value){
            if(!specs.TryGetValue(id,out var spec)||spec.kind=="action")return false;
            var x=SettingsRules.Normalize(spec,value);if(values[id]==x)return false;values[id]=x;return true;
        }
        public LayoutOverride GetLayout(string key,string mode,string orientation)=>layout.TryGetValue((key,mode,orientation),out var r)?r.Copy():null;
        public bool TryLayout(string key,string mode,string orientation,out LayoutPlacement placement){if(layout.TryGetValue((key,mode,orientation),out var r)){placement=new LayoutPlacement(r);return true;}placement=default;return false;}
        public bool SetLayout(LayoutOverride value){
            var r=SettingsRules.NormalizeLayout(value,layoutKeys);if(r==null)return false;
            layout[(r.key,r.mode,r.orientation)]=r;return true;
        }
        public void ResetLayout(string mode,string orientation){var gone=new List<(string key,string mode,string orientation)>();foreach(var r in layout)if(r.Value.mode==mode&&r.Value.orientation==orientation)gone.Add(r.Key);foreach(var id in gone)layout.Remove(id);}
        public void Restore(SettingsSave saved){
            if(saved==null||saved.version!=1)return;
            if(saved.values!=null)foreach(var r in saved.values)if(r!=null&&!string.IsNullOrEmpty(r.id))Set(r.id,r.value);
            if(saved.layout!=null)foreach(var r in saved.layout)SetLayout(r);
        }
        public SettingsSave Save(){
            var rows=new List<SavedValue>();foreach(var r in values)rows.Add(new SavedValue{id=r.Key,value=r.Value});
            rows.Sort((a,b)=>StringComparer.Ordinal.Compare(a.id,b.id));var placements=new List<LayoutOverride>();foreach(var r in layout.Values)placements.Add(r.Copy());
            placements.Sort((a,b)=>StringComparer.Ordinal.Compare(SettingsRules.LayoutId(a.key,a.mode,a.orientation),SettingsRules.LayoutId(b.key,b.mode,b.orientation)));
            return new SettingsSave{version=1,values=rows.ToArray(),layout=placements.ToArray()};
        }
    }
}
