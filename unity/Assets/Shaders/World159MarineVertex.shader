Shader "World159/MarineVertex"
{
 Properties {
  _Color ("Tint", Color) = (1,1,1,1)
  _EmissionColor ("Emission", Color) = (0,0,0,0)
  _MarineTime ("Time", Float) = 0
  _TailMotion ("Tail motion", Float) = 0
  _BedDetail ("Bed detail", Float) = 0
 }
 SubShader {
  Tags { "RenderType"="Opaque" "Queue"="Geometry" }
  Cull Off ZWrite On
  Pass {
   Tags { "LightMode"="ForwardBase" }
   CGPROGRAM
   #pragma target 3.0
   #pragma vertex vert
   #pragma fragment frag
   #pragma multi_compile_instancing
   #pragma multi_compile_fog
   #pragma multi_compile_fwdbase
   #include "UnityCG.cginc"
   #include "Lighting.cginc"
   fixed4 _Color, _EmissionColor;
   float _MarineTime,_TailMotion,_BedDetail;
   float3 _W159MarineLampPosition,_W159MarineLampDirection;
   float _W159MarineLampStrength;
   struct appdata {float4 vertex:POSITION;float3 normal:NORMAL;float4 color:COLOR;UNITY_VERTEX_INPUT_INSTANCE_ID};
   struct v2f {float4 pos:SV_POSITION;float4 color:COLOR0;float3 world:TEXCOORD0;UNITY_FOG_COORDS(1);UNITY_VERTEX_OUTPUT_STEREO};
   v2f vert(appdata v) {
    v2f o;UNITY_SETUP_INSTANCE_ID(v);UNITY_INITIALIZE_OUTPUT(v2f,o);UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
    float3 origin=mul(unity_ObjectToWorld,float4(0,0,0,1)).xyz;
    float phase=dot(origin.xz,float2(.37,-.49));
    // Reflect source Z; original tail shader uses -position.z.
    v.vertex.x+=_TailMotion*.18*smoothstep(.25,1.44,v.vertex.z)*sin(_MarineTime*8.2+phase+v.vertex.z*3);
    o.world=mul(unity_ObjectToWorld,v.vertex).xyz;
    float3 n=normalize(UnityObjectToWorldNormal(v.normal));
    float3 ambient=max(ShadeSH9(float4(n,1)),float3(.13,.13,.13));
    float3 diffuse=_LightColor0.rgb*max(0,dot(n,normalize(_WorldSpaceLightPos0.xyz)));
    float3 toLamp=_W159MarineLampPosition-o.world;float distanceToLamp=max(.01,length(toLamp));float3 L=toLamp/distanceToLamp;
    float cone=smoothstep(.90897,.982,-dot(L,_W159MarineLampDirection));
    float falloff=saturate(1-distanceToLamp/28);
    diffuse+=float3(.36,.65,1)*_W159MarineLampStrength*cone*falloff*falloff*max(0,dot(n,L));
    o.color=float4(v.color.rgb*_Color.rgb*(ambient+diffuse),1);o.pos=UnityObjectToClipPos(v.vertex);UNITY_TRANSFER_FOG(o,o.pos);return o;
   }
   fixed4 frag(v2f i):SV_Target {
    float x=i.world.x,z=-i.world.z;
    float grain=sin(x*17+z*13)*cos(z*21);
    float caustic=pow(max(0,sin(x*.64+sin(z*.43+_MarineTime*.6))),6);
    fixed4 c=i.color;c.rgb*=lerp(1,.96+grain*.045+caustic*.12*exp(min(0,i.world.y)*.11),_BedDetail);
    c.rgb+=_EmissionColor.rgb;UNITY_APPLY_FOG(i.fogCoord,c);return c;
   }
   ENDCG
  }
 }
 Fallback Off
}
