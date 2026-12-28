Shader "World159/U13/Environment" {
 Properties {
  _Color ("Color", Color) = (1,1,1,1)
  _Soft ("Soft point", Float) = 0
 }
 SubShader {
  Tags { "Queue"="Transparent" "RenderType"="Transparent" }
  Blend SrcAlpha OneMinusSrcAlpha
  ZWrite Off
  Cull Off
  Pass {
   CGPROGRAM
   #pragma vertex vert
   #pragma fragment frag
   #include "UnityCG.cginc"
   fixed4 _Color;
   float _Soft;
   struct appdata {float4 vertex:POSITION;float2 uv:TEXCOORD0;};
   struct v2f {float4 pos:SV_POSITION;float2 uv:TEXCOORD0;};
   v2f vert(appdata v){v2f o;o.pos=UnityObjectToClipPos(v.vertex);o.uv=v.uv;return o;}
   fixed4 frag(v2f i):SV_Target {float radius=length(i.uv-.5)*2;float fade=1-smoothstep(.25,1,radius);return fixed4(_Color.rgb,_Color.a*lerp(1,fade,_Soft));}
   ENDCG
  }
 }
}
