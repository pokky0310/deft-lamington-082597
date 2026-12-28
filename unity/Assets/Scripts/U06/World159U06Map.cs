using System;
using UnityEngine;
namespace World159.U06 {
    // Vector registry from Stage207, rasterized once; minimap samples the cached map at 5Hz.
    public sealed class World159U06Map : IDisposable {
        const int W=2048,H=1536,N=176;
        readonly MapData data;readonly Texture2D atlas,mini;readonly Color32[] pixels,small;
        readonly double minX,maxX,minZ,maxZ; float nextTick; double mx=double.NaN,mz;
        public bool Open{get;private set;}
        public int Corner{get;private set;}=1;
        public int Size{get;private set;}=1;
        public Func<Rect,Rect> CustomRect;public Func<float> CustomOpacity;
        public void SetLayout(int corner,int size){Corner=Mathf.Clamp(corner,0,3);Size=Mathf.Clamp(size,0,2);}
        int selected=-1;
        static Color32 R(int x,int y,int z)=>new Color32((byte)x,(byte)y,(byte)z,255);
        static Color32 PlotColor(string kind){switch(kind){case "house":return R(120,138,129);case "shop":return R(178,142,88);case "park":return R(87,123,97);case "parking":return R(95,111,121);case "factory":return R(168,120,98);case "store":return R(85,168,134);default:return R(113,129,122);}}
        public World159U06Map(MapData data){
            this.data=data??throw new ArgumentNullException(nameof(data));
            double left=double.PositiveInfinity,right=double.NegativeInfinity,top=double.PositiveInfinity,bottom=double.NegativeInfinity;
            void Extend(double x,double z){if(double.IsNaN(x)||double.IsNaN(z)||double.IsInfinity(x)||double.IsInfinity(z))return;left=Math.Min(left,x);right=Math.Max(right,x);top=Math.Min(top,z);bottom=Math.Max(bottom,z);}
            foreach(var road in data.roads??Array.Empty<Road>())foreach(var p in road.points??Array.Empty<Point>())Extend(p.x,p.z);
            if(!(right>left)||!(bottom>top))throw new ArgumentException("Original map road registry empty");
            // Keep the original coordinate aspect ratio; no stretching.
            double spanX=right-left+220,spanZ=bottom-top+220,scale=Math.Max(spanX/W,spanZ/H);double cx=(left+right)*.5,cz=(top+bottom)*.5;
            minX=cx-W*scale/2;maxX=cx+W*scale/2;minZ=cz-H*scale/2;maxZ=cz+H*scale/2;
            atlas=new Texture2D(W,H,TextureFormat.RGBA32,false);atlas.wrapMode=TextureWrapMode.Clamp;atlas.filterMode=FilterMode.Bilinear;
            mini=new Texture2D(N,N,TextureFormat.RGBA32,false);mini.wrapMode=TextureWrapMode.Clamp;mini.filterMode=FilterMode.Bilinear;
            pixels=new Color32[W*H];small=new Color32[N*N];for(int i=0;i<pixels.Length;i++)pixels[i]=R(38,59,62);
            // Native atlas y grows north/up (source z decreases).
            var coast=data.shore??Array.Empty<Point>();
            if(coast.Length>1){for(int i=1;i<coast.Length;i++){int a=X(coast[i-1].x),b=X(coast[i].x);int ya=Y(coast[i-1].z),yb=Y(coast[i].z);if(b>a)for(int x=Math.Max(0,a);x<=Math.Min(W-1,b);x++)Fill(x,0,x,Mathf.RoundToInt(Mathf.Lerp(ya,yb,(float)(x-a)/(b-a))),R(26,50,77));}
                for(int i=1;i<coast.Length;i++)Line(X(coast[i-1].x),Y(coast[i-1].z),X(coast[i].x),Y(coast[i].z),1,R(111,164,171));}
            foreach(var plot in data.plots??Array.Empty<Plot>())if(plot.w>0&&plot.d>0)Fill(X(plot.x-plot.w/2),Y(plot.z+plot.d/2),X(plot.x+plot.w/2),Y(plot.z-plot.d/2),PlotColor(plot.kind));
            foreach(var road in data.roads??Array.Empty<Road>()){var points=road.points;if(points==null)continue;int width=Mathf.Clamp(Mathf.RoundToInt((float)(road.width/scale*.59)),1,18);var color=road.kind=="dive"?R(103,174,188):road.kind=="air"?R(188,158,221):R(194,208,203);for(int i=1;i<points.Length;i++)Line(X(points[i-1].x),Y(points[i-1].z),X(points[i].x),Y(points[i].z),width,color);}
            atlas.SetPixels32(pixels);atlas.Apply(false,true);
        }
        int X(double x)=>(int)Math.Round((x-minX)/(maxX-minX)*(W-1));
        int Y(double z)=>(int)Math.Round((maxZ-z)/(maxZ-minZ)*(H-1));
        void Fill(int x,int y,int xx,int yy,Color32 c){int lo=Math.Max(0,x),hi=Math.Min(W-1,xx),bottom=Math.Max(0,y),top=Math.Min(H-1,yy);for(int j=bottom;j<=top;j++)for(int i=lo;i<=hi;i++)pixels[j*W+i]=c;}
        void Line(int x,int y,int xx,int yy,int width,Color32 c){int dx=Math.Abs(xx-x),dy=-Math.Abs(yy-y),sx=x<xx?1:-1,sy=y<yy?1:-1,err=dx+dy;int lo=width/2,hi=(width-1)/2;for(;;){Fill(x-lo,y-lo,x+hi,y+hi,c);if(x==xx&&y==yy)break;int e=err*2;if(e>=dy){err+=dy;x+=sx;}if(e<=dx){err+=dx;y+=sy;}}}
        public Rect MiniRect(){float n=Mathf.Min(Screen.height*.34f,Size==0?108:Size==1?142:176);Rect safe=Screen.safeArea;float left=safe.x+12,right=safe.xMax-n-12,top=Screen.height-safe.yMax+12,bottom=Screen.height-safe.yMin-n-12;var r=new Rect(Corner%2==0?left:right,Corner<2?top:bottom,n,n);return CustomRect!=null?CustomRect(r):r;}
        public bool Consume(Vector2 gui){
            if(Open)return true;
            if(MiniRect().Contains(gui)){Open=true;return true;}return false;
        }
        public void Close(){Open=false;}
        void UpdateMini(Pose player){if(Time.unscaledTime<nextTick&&!double.IsNaN(mx))return;nextTick=Time.unscaledTime+.2f;mx=player.x;mz=player.z;
            for(int y=0;y<N;y++)for(int x=0;x<N;x++){double u=(x+.5)/N-.5,v=(y+.5)/N-.5,rad=u*u+v*v;Color32 c=new Color32(0,0,0,0);
                if(rad<=.25){int ax=X(mx+430*u),ay=Y(mz-430*v);c=ax>=0&&ax<W&&ay>=0&&ay<H?pixels[ay*W+ax]:R(38,59,62);if(rad>.227)c=R(117,154,163);}
                small[y*N+x]=c;}mini.SetPixels32(small);mini.Apply(false,false);
        }
        static void Dot(float x,float y,float size,Color color){GUI.color=color;GUI.DrawTexture(new Rect(x-size*.5f,y-size*.5f,size,size),Texture2D.whiteTexture);GUI.color=Color.white;}
        public void Draw(Pose player,TrafficSimulation sim,Action<int> changeCount,Pose? activityTarget=null){
            UpdateMini(player);Rect r=MiniRect();GUI.depth=-80;
            if(!Open){
                GUI.color=new Color(1,1,1,CustomOpacity!=null?CustomOpacity():1);GUI.DrawTexture(r,mini);GUI.color=Color.white;foreach(var c in sim.cars){double x=(c.pose.x-mx)/430,z=(c.pose.z-mz)/430;if(x*x+z*z<.22)Dot(r.center.x+(float)x*r.width,r.center.y+(float)z*r.height,3,new Color(1,.75f,.28f));}
                if(activityTarget.HasValue){var a=activityTarget.Value;double ax=(a.x-mx)/430,az=(a.z-mz)/430,dist=Math.Sqrt(ax*ax+az*az);if(dist>.45){ax*=.45/dist;az*=.45/dist;}Dot(r.center.x+(float)ax*r.width,r.center.y+(float)az*r.height,8,new Color(.25f,1,.64f));}
                Dot(r.center.x,r.center.y,6,Color.cyan);GUI.Label(new Rect(r.center.x-8,r.y+1,25,22),"N");return;
            }
            Rect safe=Screen.safeArea;GUI.color=new Color(.04f,.09f,.12f,.97f);GUI.DrawTexture(new Rect(0,0,Screen.width,Screen.height),Texture2D.whiteTexture);GUI.color=Color.white;
            Rect view=new Rect(safe.x+14,Screen.height-safe.yMax+44,safe.width-180,safe.height-57);
            float scale=Math.Min(view.width/W,view.height/H);Rect map=new Rect(view.center.x-W*scale/2,view.center.y-H*scale/2,W*scale,H*scale);
            GUI.DrawTexture(map,atlas);
            Vector2 Project(double x,double z)=>new Vector2(map.x+(float)((x-minX)/(maxX-minX))*map.width,map.y+(float)((z-minZ)/(maxZ-minZ))*map.height);
            var p=Project(player.x,player.z);Dot(p.x,p.y,8,Color.cyan);if(activityTarget.HasValue){var a=activityTarget.Value;var q=Project(a.x,a.z);if(map.Contains(q))Dot(q.x,q.y,11,new Color(.25f,1,.64f));}
            foreach(var a in sim.data.signals){var q=Project(a.x,a.z);Dot(q.x,q.y,4,new Color(1,.36f,.2f));}
            var markers=data.markers??Array.Empty<Marker>();for(int i=0;i<markers.Length;i++){var m=markers[i];var q=Project(m.x,m.z);if(!map.Contains(q))continue;if(GUI.Button(new Rect(q.x-11,q.y-11,22,22),string.IsNullOrEmpty(m.label)?"•":m.label))selected=i;}
            GUI.Label(new Rect(safe.x+14,Screen.height-safe.yMax+8,200,30),"WORLD159 マップ");
            float col=safe.xMax-150,y=Screen.height-safe.yMax+48;GUI.Label(new Rect(col,y,138,26),"ミニマップ設定");
            if(GUI.Button(new Rect(col,y+30,138,32),"位置: "+new[]{"左上","右上","左下","右下"}[Corner]))Corner=(Corner+1)%4;
            if(GUI.Button(new Rect(col,y+66,138,32),"サイズ: "+new[]{"小","中","大"}[Size]))Size=(Size+1)%3;
            if(GUI.Button(new Rect(col,y+102,138,32),"CPU車: "+sim.cars.Length)){int[] levels={0,18,60,100,150};int index=Array.IndexOf(levels,sim.cars.Length);changeCount(levels[(index+1)%levels.Length]);}
            if(selected>=0&&selected<markers.Length)GUI.Box(new Rect(col,y+140,138,62),markers[selected].name);
            if(GUI.Button(new Rect(safe.xMax-85,Screen.height-safe.yMax+6,72,32),"閉じる"))Close();
        }
        public void Dispose(){UnityEngine.Object.Destroy(atlas);UnityEngine.Object.Destroy(mini);}
    }
}
