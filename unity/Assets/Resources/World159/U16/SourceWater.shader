Shader "World159/U16/SourceWater" {
 Properties {
  _SourceMask ("Original alpha mask",2D)="white"{}
  _Cutoff ("Original alpha cutoff",Float)=0
  _Sea ("Original sea material",Float)=0
  _ShoreTex ("Original shoreline lookup",2D)="black"{}
  _CoastTex ("Original coast ripple",2D)="gray"{}
  _Horizon ("Original horizon linear RGB",Vector)=(.03688945,.20155625,.31398871,0)
 }
 SubShader {
  Tags {"RenderType"="Opaque" "Queue"="Geometry"}
  Cull Off
  CGPROGRAM
  #pragma surface surf Standard fullforwardshadows finalcolor:FinishWater
  #pragma target 3.0
  sampler2D _SourceMask,_ShoreTex,_CoastTex;
  float _Cutoff,_Sea,_World159Phase4Wave,_World159WaterHigh;
  float4 _Horizon;
  struct Input {float3 worldPos;float2 uv_SourceMask;};
  void surf(Input IN,inout SurfaceOutputStandard o){
   float2 p=float2(IN.worldPos.x,-IN.worldPos.z);float t=_Time.y;
   if(_Cutoff>0)clip(tex2D(_SourceMask,IN.uv_SourceMask).a-_Cutoff);
   float shore=_Sea>.5?max(0,p.y-(400+510*tex2D(_ShoreTex,float2(saturate((p.x+1100)/2200),.5)).r)):46;
   float ripple=_World159Phase4Wave>.01?sin(dot(p,float2(.43,.68))+t)*sin(dot(p,float2(-.72,.32))-t*.73):0;
   float3 rgb=lerp(float3(.052,.136,.17),float3(.014,.044,.135),smoothstep(0,110,shore))*(.88+.15*ripple);
   float dist=distance(_WorldSpaceCameraPos,IN.worldPos);
   float wave=sin(dot(p,float2(.37,.91))-t*1.12);
   rgb+=float3(.07,.10,.14)*pow(max(0,wave*ripple),6)*(1-smoothstep(85,350,dist));
   float edge=1-smoothstep(.35,2.7,shore);
   float foam=smoothstep(.55,.88,sin(shore*4.2-t*1.55+sin(p.x*.48)*.7));
   rgb=lerp(rgb,float3(.36,.49,.48),edge*foam*.52);
   if(_World159WaterHigh>.5&&_World159Phase4Wave>.01){
    float swell=sin(dot(p,float2(.19,.27))-t*.69);
    float chop=sin(dot(p,float2(1.73,-.89))+t*1.61);
    rgb+=float3(.03,.10,.115)*(1-smoothstep(80,440,dist))*pow(max(0,swell*.77+chop*.23),4);
   }
   float rough=_Sea>.5?.65:.54;
   if(_Sea>.5){
    float coast=1-smoothstep(160,420,length(p-float2(-885,338)));
    float cr=tex2D(_CoastTex,p.yx/48+float2(.008,-.004)*t).r;
    rgb*=lerp(1,.8+.24*cr,coast);rough=lerp(rough,.57+.15*cr,coast);
   }
   // Native PBR adaptation: original formula in source world XZ, tangent-normal perturbation.
   o.Albedo=rgb;o.Metallic=0;o.Smoothness=1-rough;o.Alpha=1;
   o.Normal=float3(0,0,1);if(_World159Phase4Wave>.01)o.Normal=normalize(o.Normal+_World159Phase4Wave*float3(ripple*.16+sin(dot(p,float2(1.19,-.83))+t*1.7)*.065,cos(p.y*.63+t*.9)*.085,0));
  }
  void FinishWater(Input IN,SurfaceOutputStandard o,inout fixed4 color){
   if(_Sea>.5){
    float2 p=float2(IN.worldPos.x,-IN.worldPos.z);float t=_Time.y;
    float wave=.5+.5*sin(dot(p,float2(.24,.58))-t*.8)*sin(dot(p,float2(-.77,.31))+t*.52);
    color.rgb=lerp(color.rgb,lerp(float3(.025,.075,.19),float3(.045,.122,.23),wave),.42);
    color.rgb=lerp(color.rgb,_Horizon.rgb,smoothstep(1920,2198,p.y));
   }
  }
  ENDCG
 }
 FallBack Off
}
