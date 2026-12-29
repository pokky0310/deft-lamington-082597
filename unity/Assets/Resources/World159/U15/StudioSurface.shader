Shader "World159/U15/StudioSurface" {
 Properties { _Color ("Source studio color",Color)=(1,1,1,1) }
 SubShader {
  Tags {"RenderType"="Opaque" "Queue"="Geometry"}
  Cull Off ZWrite On
  Pass {
   CGPROGRAM
   #pragma vertex vert
   #pragma fragment frag
   #include "UnityCG.cginc"
   fixed4 _Color;
   struct v2f{float4 pos:SV_POSITION;};
   v2f vert(float4 p:POSITION){v2f o;o.pos=UnityObjectToClipPos(p);return o;}
   fixed4 frag(v2f i):SV_Target{return _Color;}
   ENDCG
  }
 }
}
