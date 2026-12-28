using System;
using System.Threading;
using UnityEngine;

namespace World159.U13 {
 // Original Stage207 procedural vehicle/weather EFFECTS (no music).
 // Audio thread touches only primitive values; synthesis starts lazily after user input and nonzero volume.
 [RequireComponent(typeof(AudioSource))]
 public sealed class World159U13Audio : MonoBehaviour {
    AudioSource source;AudioClip clip;int rate=48000;bool gesture,paused;string lastMode="";
    volatile float frequency=55,engineGain=.12f,noiseGain=.018f,cutoff=970,master;
    int transformPulse,thunderPulse;
    uint random=0x183da21fu;double phase,previousNoise,filteredNoise,hz=55,eg=.12,ng=.018,mg;
    double pulseA,pulseB,pa,pb;
    void Awake(){source=GetComponent<AudioSource>();source.playOnAwake=false;source.loop=true;source.spatialBlend=0;source.volume=1;rate=Math.Max(8000,AudioSettings.outputSampleRate);}
    public void Tick(bool visible,string vehicle,string mode,bool transition,string weather,double speed,bool thunder){
        if(Input.touchCount>0||Input.GetMouseButtonDown(0)||Input.anyKeyDown)gesture=true;
        bool wet=mode=="dive";float v=(float)Math.Abs(speed);
        float fundamental=vehicle=="arc"?48:vehicle=="nexus01"?69:vehicle=="manta"?51:vehicle=="fractal01"?42:vehicle=="prism03"?84:55;
        frequency=fundamental+v*(mode=="air"?4:2.8f)+(wet?-15:0);
        engineGain=wet?.09f:.12f+Mathf.Min(.16f,v*.004f);
        cutoff=wet?210:weather=="rain"||weather=="storm"?2100:970;
        noiseGain=wet?.25f:weather=="rain"||weather=="storm"||weather=="sand"?.17f:mode=="air"?.085f:.018f;
        master=visible&&!paused?.32f:0;
        string target=transition?"transform":mode;
        bool audible=gesture&&!paused&&AudioListener.volume>0;
        if(lastMode!=""&&lastMode!=target&&visible&&audible)Interlocked.Exchange(ref transformPulse,1);
        if(thunder&&audible&&visible)Interlocked.Exchange(ref thunderPulse,1);
        lastMode=target;
        if(audible&&visible){
            if(!clip){clip=AudioClip.Create("WORLD159 source-style procedural effects",rate*2,1,rate,true,Read);source.clip=clip;}
            if(!source.isPlaying)source.Play();
        }else if(source.isPlaying&&(paused||AudioListener.volume<=0))source.Pause();
    }
    static double Tri(double x)=>4*Math.Abs(x-Math.Floor(x+.5))-1;
    double Noise(){random^=random<<13;random^=random>>17;random^=random<<5;return (double)random/uint.MaxValue*2-1;}
    void Read(float[] data){
        if(Interlocked.Exchange(ref transformPulse,0)==1){pulseA=.39;pa=0;}
        if(Interlocked.Exchange(ref thunderPulse,0)==1){pulseB=.89;pb=0;}
        double dt=1.0/rate, a=1-Math.Exp(-dt/.11),b=1-Math.Exp(-dt/.13),c=1-Math.Exp(-dt/.16),d=1-Math.Exp(-dt/.08);
        double filter=1-Math.Exp(-2*Math.PI*Math.Min(rate*.45,cutoff)*dt);
        float targetHz=frequency,targetEg=engineGain,targetNg=noiseGain,targetMg=master;
        for(int i=0;i<data.Length;i++){
            hz+=(targetHz-hz)*a;eg+=(targetEg-eg)*b;ng+=(targetNg-ng)*c;mg+=(targetMg-mg)*d;
            phase=(phase+Math.Max(1,hz)*dt)%1;previousNoise=.62*previousNoise+.38*Noise();filteredNoise+=(previousNoise-filteredNoise)*filter;
            double y=Tri(phase)*eg+filteredNoise*ng;
            if(pulseA>0){double t=1-pulseA/.39;pa=(pa+162*Math.Pow(67.0/162,t)*dt)%1;y+=Tri(pa)*.22*Math.Pow(.001/.22,t);pulseA-=dt;}
            if(pulseB>0){double t=1-pulseB/.89;pb=(pb+73*Math.Pow(28.0/73,t)*dt)%1;y+=Tri(pb)*.4*Math.Pow(.001/.4,t);pulseB-=dt;}
            data[i]=(float)Math.Max(-1,Math.Min(1,y*mg));
        }
    }
    void OnApplicationPause(bool p){paused=p;if(p)master=0;}
    void OnDisable(){master=0;if(source)source.Pause();}
    void OnDestroy(){if(source)source.Stop();if(clip)Destroy(clip);}
 }
}
