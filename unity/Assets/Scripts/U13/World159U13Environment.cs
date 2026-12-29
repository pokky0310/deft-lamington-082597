using System;
using UnityEngine;
using UnityEngine.Rendering;
using World159.U04;
using World159.U07;

namespace World159.U13 {
 // Runs after U04 camera and U09 water atmosphere. No weather or lighting writes into the garage or underwater fog.
 [DefaultExecutionOrder(120)]
 public sealed class World159U13Environment : MonoBehaviour {
    public World159U04GaragePlayer player;public World159U13Audio audio;
    public bool Ready{get;private set;}
    public string Weather=>sample.weather??"clear";
    public string TimeOfDay=>sample.time??"day";
    public int WeatherCount=>sample.count;
    string requestWeather="clear",requestTime="day",effects="medium",cameraEffects="weak",quality="low";
    EnvironmentClock clock;EnvSnapshot sample;NeoTimeAttack race;
    const string SaveKey="world159.native.neo-loop.v1";
    Mesh rainMesh,pointMesh,lampMesh,markerMesh;
    GameObject root,rainObj,pointObj,lampObj,moonObj,markerObj;
    Material rainMaterial,pointMaterial,lampMaterial,moonMaterial,markerMaterial;
    readonly Vector3[] rainVertices=new Vector3[840],pointVertices=new Vector3[1240];
    readonly int[] rainIndices=new int[840],pointIndices=new int[1860];
    readonly Vector2[] pointUV=new Vector2[1240];
    Light sun;Quaternion initialSun;Color initialSunColor;float initialSunIntensity;
    bool skyCaptured,baseFog;FogMode baseMode;float baseDensity;Color baseFogColor,baseBackground,baseAmbient;
    string perfPhase="";bool wasOutside;float meshClock,hudClock,finishUntil;int lastRain=-1,lastPoints=-1;string raceText="",weatherText="";
    GUIStyle hud;
    static readonly Color32 Gold=new Color32(255,203,97,255);
    static Color Hex(int c,float alpha=1)=>new Color(((c>>16)&255)/255f,((c>>8)&255)/255f,(c&255)/255f,alpha);
    static Vector3 Native(EnvPoint p)=>new Vector3((float)p.x,(float)p.y,(float)-p.z);
    static EnvPoint Source(Vector3 p)=>new EnvPoint(p.x,p.y,-p.z);
    static void Visible(GameObject obj,bool value){if(obj&&obj.activeSelf!=value)obj.SetActive(value);}
    Material MakeMaterial(Shader shader,Color color,bool soft=false){var m=new Material(shader){name="U13 "+color};m.color=color;m.SetFloat("_Soft",soft?1:0);return m;}
    GameObject MeshObject(string name,Mesh mesh,Material material){
        var o=new GameObject(name);o.transform.SetParent(root.transform,false);o.AddComponent<MeshFilter>().sharedMesh=mesh;
        var r=o.AddComponent<MeshRenderer>();r.sharedMaterial=material;r.shadowCastingMode=ShadowCastingMode.Off;r.receiveShadows=false;r.lightProbeUsage=LightProbeUsage.Off;
        o.SetActive(false);return o;
    }
    void Awake(){
        try {
            if(!player||!player.driver)throw new InvalidOperationException("U12 player/driver missing");
            var asset=Resources.Load<TextAsset>("World159/U13/regions");var shader=Resources.Load<Shader>("World159/U13/Environment");
            if(!asset||!shader)throw new InvalidOperationException("Pinned U13 source assets missing");
            clock=new EnvironmentClock(JsonUtility.FromJson<SourceRegions>(asset.text));
            NeoBest best=null;try{if(PlayerPrefs.HasKey(SaveKey))best=JsonUtility.FromJson<NeoBest>(PlayerPrefs.GetString(SaveKey));}catch(Exception ex){Debug.LogWarning("NEO best restore: "+ex.Message);}
            race=new NeoTimeAttack(best);
            root=new GameObject("U13 original environment");
            rainMaterial=MakeMaterial(shader,Hex(0xb5d9eb,.46f));pointMaterial=MakeMaterial(shader,Hex(0xc1e1ff,.55f),true);
            lampMaterial=MakeMaterial(shader,Hex(0xffcd80));moonMaterial=MakeMaterial(shader,Hex(0xd7e5ff));markerMaterial=MakeMaterial(shader,Gold);
            rainMesh=new Mesh{name="Original rain streak pool"};rainMesh.MarkDynamic();
            for(int i=0;i<rainIndices.Length;i++)rainIndices[i]=i;
            rainMesh.vertices=rainVertices;rainMesh.SetIndices(rainIndices,0,0,MeshTopology.Lines,0,false);rainMesh.bounds=new Bounds(Vector3.zero,new Vector3(64,30,64));
            rainObj=MeshObject("Rain",rainMesh,rainMaterial);
            pointMesh=new Mesh{name="Original weather point pool"};pointMesh.MarkDynamic();
            for(int i=0;i<310;i++){int j=i*4,k=i*6;pointUV[j]=Vector2.zero;pointUV[j+1]=Vector2.right;pointUV[j+2]=Vector2.one;pointUV[j+3]=Vector2.up;pointIndices[k]=j;pointIndices[k+1]=j+1;pointIndices[k+2]=j+2;pointIndices[k+3]=j;pointIndices[k+4]=j+2;pointIndices[k+5]=j+3;}
            pointMesh.vertices=pointVertices;pointMesh.uv=pointUV;pointMesh.SetIndices(pointIndices,0,0,MeshTopology.Triangles,0,false);pointMesh.bounds=new Bounds(Vector3.zero,new Vector3(60,28,60));pointObj=MeshObject("Weather points",pointMesh,pointMaterial);
            lampMesh=NightLamps();lampObj=MeshObject("NEO CENTRAL night lamps",lampMesh,lampMaterial);
            markerMesh=Torus();markerObj=MeshObject("NEO CENTRAL time attack checkpoint",markerMesh,markerMaterial);
            moonObj=GameObject.CreatePrimitive(PrimitiveType.Sphere);moonObj.name="Original moon";moonObj.transform.SetParent(root.transform,false);moonObj.transform.localScale=Vector3.one*26;
            var collider=moonObj.GetComponent<Collider>();if(collider){collider.enabled=false;Destroy(collider);}
            var mr=moonObj.GetComponent<MeshRenderer>();mr.sharedMaterial=moonMaterial;mr.shadowCastingMode=ShadowCastingMode.Off;mr.receiveShadows=false;moonObj.SetActive(false);
            Ready=true;
        }catch(Exception e){Debug.LogException(e);enabled=false;}
    }
    public void Configure(string weather,string time,string amount,string vibration,string tier){requestWeather=weather;requestTime=time;effects=amount;cameraEffects=vibration;quality=tier;}
    public void CancelRace(){if(Ready&&race.Armed)race.Arm();finishUntil=0;raceText="";}
    public bool ToggleRace(){if(!Ready)return false;race.Arm();finishUntil=0;raceText=race.Armed?"スタートへ":"中止";return true;}
    Mesh Torus(){
        const int ring=28,tube=6;var v=new Vector3[(ring+1)*(tube+1)];var tris=new int[ring*tube*6];int n=0;
        for(int i=0;i<=ring;i++){float a=i*Mathf.PI*2/ring;for(int j=0;j<=tube;j++){float b=j*Mathf.PI*2/tube,r=3+.105f*Mathf.Cos(b);v[i*(tube+1)+j]=new Vector3(r*Mathf.Cos(a),r*Mathf.Sin(a),-.105f*Mathf.Sin(b));}}
        for(int i=0;i<ring;i++)for(int j=0;j<tube;j++){int a=i*(tube+1)+j,b=a+tube+1;tris[n++]=a;tris[n++]=b;tris[n++]=b+1;tris[n++]=a;tris[n++]=b+1;tris[n++]=a+1;}
        var m=new Mesh{name="Source torus 3.0 / .105 / 6 / 28"};m.vertices=v;m.triangles=tris;m.RecalculateBounds();return m;
    }
    Mesh NightLamps(){
        var v=new Vector3[70*8];var inds=new int[70*36];int[] cube={0,2,1,0,3,2,4,5,6,4,6,7,0,1,5,0,5,4,1,2,6,1,6,5,2,3,7,2,7,6,3,0,4,3,4,7};
        Vector3[] corners={new Vector3(-.24f,-.12f,-.0425f),new Vector3(.24f,-.12f,-.0425f),new Vector3(.24f,.12f,-.0425f),new Vector3(-.24f,.12f,-.0425f),new Vector3(-.24f,-.12f,.0425f),new Vector3(.24f,-.12f,.0425f),new Vector3(.24f,.12f,.0425f),new Vector3(-.24f,.12f,.0425f)};
        for(int i=0;i<70;i++){var p=new Vector3((float)clock.City.x-140+i%14*22,2.9f+(i/14)*1.25f,(float)-clock.City.z+62-(i/14)*26);
            for(int j=0;j<8;j++)v[i*8+j]=p+corners[j];for(int j=0;j<36;j++)inds[i*36+j]=i*8+cube[j];}
        var m=new Mesh{name="70 original night lamp boxes"};m.vertices=v;m.triangles=inds;m.RecalculateBounds();return m;
    }
    void CaptureSky(){
        baseFog=RenderSettings.fog;baseMode=RenderSettings.fogMode;baseDensity=RenderSettings.fogDensity;baseFogColor=RenderSettings.fogColor;baseAmbient=RenderSettings.ambientLight;baseBackground=player.view.backgroundColor;skyCaptured=true;
    }
    void FindSun(){
        if(sun)return;
        foreach(var l in player.residenceLights??Array.Empty<Light>())if(l&&l.type==LightType.Directional){sun=l;break;}
        if(sun){initialSun=sun.transform.rotation;initialSunColor=sun.color;initialSunIntensity=sun.intensity;}
    }
    void RestoreSun(){if(sun){sun.transform.rotation=initialSun;sun.intensity=initialSunIntensity;sun.color=initialSunColor;}sun=null;}
    void RestoreSky(){
        if(!skyCaptured||!player||!player.view)return;
        RenderSettings.fog=baseFog;RenderSettings.fogMode=baseMode;RenderSettings.fogDensity=baseDensity;RenderSettings.fogColor=baseFogColor;RenderSettings.ambientLight=baseAmbient;player.view.backgroundColor=baseBackground;RestoreSun();skyCaptured=false;
    }
    // Dawn/dusk/night palette is an explicitly native adaptation until the original game.changeTime palette is captured.
    void ApplySky(Vector3 focus,bool underwater){
        if(underwater)return;
        if(!skyCaptured)CaptureSky();FindSun();
        Color fog=baseFogColor,background=baseBackground,ambient=baseAmbient;
        float brightness=1;Color tint=Color.white;
        if(sample.time=="dawn"){tint=Hex(0xffc8a4);brightness=.76f;background=Color.Lerp(baseBackground,Hex(0xf2b89c),.37f);fog=Color.Lerp(baseFogColor,Hex(0xd6b7a8),.34f);}
        else if(sample.time=="dusk"){tint=Hex(0xff9870);brightness=.48f;background=Color.Lerp(baseBackground,Hex(0xb87763),.55f);fog=Color.Lerp(baseFogColor,Hex(0xb78c85),.45f);}
        else if(sample.time=="night"){tint=Hex(0x9db8ff);brightness=.17f;background=Color.Lerp(baseBackground,Hex(0x14253e),.93f);fog=Color.Lerp(baseFogColor,Hex(0x21394e),.82f);}
        ambient*=Mathf.Lerp(.35f,1,brightness);ambient.a=1;RenderSettings.ambientLight=ambient;player.view.backgroundColor=background;
        if(sun){Vector3 dir=focus-Native(sample.sun);if(dir.sqrMagnitude>.001f)sun.transform.rotation=Quaternion.LookRotation(dir,Vector3.up);sun.color=initialSunColor*tint;sun.intensity=initialSunIntensity*brightness;}
        RenderSettings.fogMode=sample.fogDensity>0?FogMode.ExponentialSquared:baseMode;
        RenderSettings.fog=sample.fogDensity>0||baseFog;RenderSettings.fogDensity=sample.fogDensity>0?(float)sample.fogDensity:baseDensity;
        if(sample.fogDensity>0)fog=Color.Lerp(fog,Hex(sample.tint),.58f);
        if(sample.flash&&sample.fogDensity>0)fog=Color.Lerp(fog,Hex(0xcbd9f4),.65f);
        RenderSettings.fogColor=fog;
    }
    void WeatherMeshes(float dt,Vector3 focus){
        bool rain=sample.rain,points=!rain&&sample.count>0;Visible(rainObj,rain);Visible(pointObj,points);
        if(!rain&&!points)return;
        rainObj.transform.position=pointObj.transform.position=focus;
        meshClock+=dt;if(meshClock<.05f&&lastRain==(rain?sample.count:0)&&lastPoints==(points?sample.count:0))return;meshClock=0;
        if(rain){
            int n=sample.count;for(int i=0;i<n;i++){var p=Native(clock.Rain(i));rainVertices[i*2]=p;rainVertices[i*2+1]=p+new Vector3(.12f,-.66f,-.03f);}
            rainMesh.SetVertices(rainVertices,0,rainVertices.Length);if(lastRain!=n)rainMesh.SetIndices(rainIndices,0,n*2,MeshTopology.Lines,0,false);lastRain=n;lastPoints=0;
        }else{
            int n=sample.count;float half=(sample.weather=="cloud"?3.7f:sample.weather=="sand"?.31f:.15f)*.5f;
            Vector3 right=player.view.transform.right*half,up=player.view.transform.up*half;
            for(int i=0;i<n;i++){var p=Native(clock.Particle(i,sample.weather));int j=i*4;pointVertices[j]=p-right-up;pointVertices[j+1]=p+right-up;pointVertices[j+2]=p+right+up;pointVertices[j+3]=p-right+up;}
            pointMesh.SetVertices(pointVertices,0,pointVertices.Length);if(lastPoints!=n)pointMesh.SetIndices(pointIndices,0,n*6,MeshTopology.Triangles,0,false);lastPoints=n;lastRain=0;
            pointMaterial.color=Hex(sample.tint!=0?sample.tint:0xc5e2ff,sample.weather=="cloud"?.29f:.58f);
        }
    }
    static string Label(string id)=>id=="dawn"?"朝":id=="day"?"昼":id=="dusk"?"夕方":id=="night"?"夜":id=="rain"?"雨":id=="fog"?"霧":id=="storm"?"雷雨":id=="sand"?"砂嵐":id=="cloud"?"雲海":id=="deep"?"深海":"晴れ";
    void LateUpdate(){
        if(!Ready||!player||!player.driver||!player.PlayableReady||!player.view)return;
        var driver=player.driver;bool outside=driver&&driver.Outdoor;bool mounted=outside&&driver.Mounted;
        bool morph=mounted&&driver.MorphAvailable;string mode=!morph?"land":driver.morph.Mode==NexusMode.Air?"air":driver.morph.Mode==NexusMode.Sea?"sea":driver.morph.Mode==NexusMode.Dive?"dive":"land";
        Vector3 focus=mounted?driver.car.transform.position:player.Feet;float dt=Mathf.Min(Time.deltaTime,.1f);
        bool underwater=player.marine&&player.marine.Underwater;
        string phase=outside?(mounted?mode:"outdoor-walk"):(driver.Transferring?"transfer":player.State.AtHouse?"residence":player.State.InPassenger?"passenger-lift":"garage");
        if(perfPhase!=phase){perfPhase=phase;World159.Performance.World159PerformanceProbe.MarkPhase(phase);}
        sample=clock.Tick(dt,Source(focus),mode,quality,requestWeather,requestTime,effects,cameraEffects,mounted?driver.Speed:0,player.FirstPerson);
        if(outside&&!wasOutside&&!underwater)CaptureSky();
        if(!outside&&wasOutside){
            // U04 has already restored garage/transfer fog this frame: do not overwrite it with stale outdoor state.
            RestoreSun();skyCaptured=false;
        }
        wasOutside=outside;
        Visible(moonObj,outside&&sample.moon&&!underwater);Visible(lampObj,outside&&sample.lamps&&!underwater);
        if(outside){
            if(sample.moon)moonObj.transform.position=Native(sample.moonPosition);
            ApplySky(focus,underwater);WeatherMeshes(dt,focus);
            if(mounted&&!underwater&&sample.bob!=0)player.view.transform.position+=Vector3.up*(float)sample.bob;
            // Camera orientation changes are intentionally not forced: U07's original steering and manual camera take priority.
        }else{Visible(rainObj,false);Visible(pointObj,false);}
        bool hidden=!mounted;
        if(audio)audio.Tick(mounted,player.parking?player.parking.ActiveVehicleId:"nexus01",mode,morph&&driver.morph.Transforming,sample.weather,driver.Speed,sample.thunder);
        var old=race.Best;
        if(!(player.settings&&player.settings.ModalFreeze)&&race.Tick(dt,Source(focus),mode,morph&&driver.morph.Transforming,hidden,player.parking?player.parking.ActiveVehicleId:"nexus01",driver.SourceYaw,driver.Speed)){
            finishUntil=Time.unscaledTime+3.5f;raceText="ゴール · "+race.Last.Value.ToString("0.00")+" s · ベスト "+race.Best.seconds.ToString("0.00")+" s";
            if(race.Best!=old){PlayerPrefs.SetString(SaveKey,JsonUtility.ToJson(race.Best));PlayerPrefs.Save();}
        }
        Visible(markerObj,race.Armed&&!hidden);
        if(race.Armed&&!hidden){var goal=race.Goal;markerObj.transform.SetPositionAndRotation(Native(goal),Quaternion.Euler(0,-(race.Index%2)*90,0));}
        hudClock+=dt;if(hudClock>=.15f){hudClock=0;weatherText=Label(sample.time)+" · "+Label(sample.weather);
            if(race.Armed&&!hidden){var g=race.Goal;double x=focus.x-g.x,z=-focus.z-g.z;raceText=(race.Active?"ラップ "+race.Elapsed.ToString("0.00")+" s · CP "+(race.Index-1)+"/3":"スタートへ")+" · "+Math.Round(Math.Sqrt(x*x+z*z))+" m · "+Math.Round(Math.Abs(driver.Speed)*3.6)+" km/h";}}
    }
    void OnGUI(){
        if(!Ready||!wasOutside||Event.current.type!=EventType.Repaint||player.settings&&player.settings.SuppressGameHud||player.parking&&player.parking.MenuOpen||player.activities&&player.activities.MenuOpen||player.driver.traffic&&player.driver.traffic.MapOpen)return;
        var s=Screen.safeArea;float k=Mathf.Clamp(Mathf.Min(s.width/844,s.height/390),.65f,2);
        if(hud==null)hud=new GUIStyle(GUI.skin.label){normal={textColor=Color.white},fontSize=13,alignment=TextAnchor.MiddleLeft};hud.fontSize=Mathf.RoundToInt(13*k);
        void Line(Rect rect,string label){GUI.color=new Color(.06f,.12f,.18f,.86f);GUI.DrawTexture(rect,Texture2D.whiteTexture);GUI.color=Color.white;GUI.Label(new Rect(rect.x+7*k,rect.y,rect.width-14*k,rect.height),label,hud);}
        float top=Screen.height-s.yMax;
        Line(new Rect(s.x+16*k,top+75*k,154*k,28*k),weatherText);
        if(player.driver.Mounted&&(race.Armed||Time.unscaledTime<finishUntil))Line(new Rect(s.x+16*k,top+109*k,300*k,30*k),raceText);
    }
    void OnDisable(){if(wasOutside&&player&&(!player.marine||!player.marine.Underwater))RestoreSky();else RestoreSun();Visible(root,false);wasOutside=false;}
    void OnEnable(){Visible(root,true);}
    void OnDestroy(){
        if(root)Destroy(root);
        foreach(var m in new[]{rainMesh,pointMesh,lampMesh,markerMesh})if(m)Destroy(m);
        foreach(var m in new[]{rainMaterial,pointMaterial,lampMaterial,moonMaterial,markerMaterial})if(m)Destroy(m);
    }
 }
}
