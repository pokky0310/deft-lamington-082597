Shader "WORLD159/MobileUnlit" {
    Properties {
        _MainTex ("Surface texture", 2D) = "white" {}
        _Color ("Tint", Color) = (1,1,1,1)
        _VertexColor ("Baked vertex colors", Range(0,1)) = 1
        [Enum(UnityEngine.Rendering.BlendMode)] _SrcBlend ("Src blend", Float) = 1
        [Enum(UnityEngine.Rendering.BlendMode)] _DstBlend ("Dst blend", Float) = 0
        [Toggle] _ZWrite ("Depth write", Float) = 1
    }
    SubShader {
        Tags { "RenderType"="Opaque" "Queue"="Geometry" }
        Cull Off
        ZWrite [_ZWrite]
        Blend [_SrcBlend] [_DstBlend]
        Pass {
            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma target 2.0
            #include "UnityCG.cginc"
            struct appdata { float4 vertex : POSITION; float2 uv : TEXCOORD0; fixed4 color : COLOR; };
            struct v2f { float4 pos : SV_POSITION; float2 uv : TEXCOORD0; fixed4 color : COLOR; };
            sampler2D _MainTex; fixed4 _Color; half _VertexColor;
            v2f vert(appdata v) { v2f o; o.pos=UnityObjectToClipPos(v.vertex); o.uv=v.uv; o.color=lerp(fixed4(1,1,1,1),v.color,_VertexColor)*_Color; return o; }
            fixed4 frag(v2f i) : SV_Target { return tex2D(_MainTex,i.uv)*i.color; }
            ENDCG
        }
    }
    Fallback Off
}
