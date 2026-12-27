#!/usr/bin/env python3
"""Actual surfaceless Mesa/GLES3 geometry A/B render; NOT a Unity render or mobile FPS test."""
import os,sys,ctypes as C,json,math
from pathlib import Path
import numpy as np
from PIL import Image
from prepare_unity import read_glb
os.environ.setdefault('LIBGL_ALWAYS_SOFTWARE','1')
E=C.CDLL('libEGL.so.1');G=C.CDLL('libGLESv2.so.2');P=C.c_void_p;I=C.c_int;U=C.c_uint;F=C.c_float;B=C.c_ubyte
def bind(lib,n,r,*args):
    f=getattr(lib,n);f.restype=r;f.argtypes=args;return f
def egl(n,r,*args):return bind(E,n,r,*args)
def gl(n,r,*args):return bind(G,n,r,*args)
def ptr(a):return a.ctypes.data_as(P)
def ints(*v):return (I*len(v))(*v)
W,H=960,540;D=egl('eglGetPlatformDisplay',P,U,P,P)(0x31DD,None,None)
a,b=I(),I();assert egl('eglInitialize',U,P,C.POINTER(I),C.POINTER(I))(D,C.byref(a),C.byref(b))
assert egl('eglBindAPI',U,U)(0x30A0)
config=P();num=I();attr=ints(0x3033,1,0x3040,0x40,0x3024,8,0x3023,8,0x3022,8,0x3025,24,0x3038)
assert egl('eglChooseConfig',U,P,C.POINTER(I),C.POINTER(P),I,C.POINTER(I))(D,attr,C.byref(config),1,C.byref(num)) and num.value
surf=egl('eglCreatePbufferSurface',P,P,P,C.POINTER(I))(D,config,ints(0x3057,W,0x3056,H,0x3038))
ctx=egl('eglCreateContext',P,P,P,P,C.POINTER(I))(D,config,None,ints(0x3098,3,0x3038));assert surf and ctx
assert egl('eglMakeCurrent',U,P,P,P,P)(D,surf,surf,ctx)
renderer=gl('glGetString',C.c_char_p,U)(0x1F01).decode();print('PROXY_RENDERER',renderer,flush=True)
def shader(typ,src):
    s=gl('glCreateShader',U,U)(typ);b=C.c_char_p(src.encode());gl('glShaderSource',None,U,I,C.POINTER(C.c_char_p),P)(s,1,C.byref(b),None);gl('glCompileShader',None,U)(s)
    ok=I();gl('glGetShaderiv',None,U,U,C.POINTER(I))(s,0x8B81,C.byref(ok));assert ok.value
    return s
vs=shader(0x8B31,'#version 300 es\nlayout(location=0) in vec3 pos;layout(location=1) in vec4 color;uniform mat4 mvp;out vec4 c;void main(){c=color;gl_Position=mvp*vec4(pos,1.);}')
fs=shader(0x8B30,'#version 300 es\nprecision mediump float;in vec4 c;out vec4 frag;void main(){frag=c;}')
prog=gl('glCreateProgram',U)();attach=gl('glAttachShader',None,U,U);attach(prog,vs);attach(prog,fs);gl('glLinkProgram',None,U)(prog);ok=I();gl('glGetProgramiv',None,U,U,C.POINTER(I))(prog,0x8B82,C.byref(ok));assert ok.value
gl('glUseProgram',None,U)(prog);loc=gl('glGetUniformLocation',I,U,C.c_char_p)(prog,b'mvp');assert loc>=0
gen=gl('glGenBuffers',None,I,C.POINTER(U));buf=gl('glBindBuffer',None,U,U);data=gl('glBufferData',None,U,C.c_ssize_t,P,U)
genvao=gl('glGenVertexArrays',None,I,C.POINTER(U));bindvao=gl('glBindVertexArray',None,U);enableAttr=gl('glEnableVertexAttribArray',None,U);attribute=gl('glVertexAttribPointer',None,U,I,U,B,I,P)
draw=gl('glDrawElements',None,U,I,U,P);uniform=gl('glUniformMatrix4fv',None,I,I,B,P)
enable=gl('glEnable',None,U);disable=gl('glDisable',None,U);depthmask=gl('glDepthMask',None,B)
gl('glViewport',None,I,I,I,I)(0,0,W,H);enable(0x0B71);gl('glDepthFunc',None,U)(0x0203);gl('glBlendFunc',None,U,U)(0x0302,0x0303)
def upload(root):
    d,acc=read_glb(root/'house_batched.glb');items=[]
    for node in d['nodes']:
        p=d['meshes'][node['mesh']]['primitives'][0];v=np.ascontiguousarray(acc(p['attributes']['POSITION'])+np.array(node['translation'],'f4'));c=np.ascontiguousarray(acc(p['attributes']['COLOR_0']));ix=np.ascontiguousarray(acc(p['indices']),dtype='u4')
        vao=U();genvao(1,C.byref(vao));bindvao(vao);ids=(U*3)();gen(3,ids)
        for j,arr,target in [(0,v,0x8892),(1,c,0x8892),(2,ix,0x8893)]:
            buf(target,ids[j]);data(target,arr.nbytes,ptr(arr),0x88E4)
            if j<2:enableAttr(j);attribute(j,3 if j==0 else 4,0x1406 if j==0 else 0x1401,0 if j==0 else 1,0,None)
        items.append((vao,ids,len(ix),int(p['material']),v.mean(0)))
    return items
def norm(x):return x/np.linalg.norm(x)
def camera(eye,target):
    eye=np.array(eye);f=norm(np.array(target)-eye);s=norm(np.cross(f,[0,1,0]));u=np.cross(s,f);V=np.eye(4);V[:3,:3]=[s,u,-f];V[:3,3]=-V[:3,:3]@eye
    near=.07;far=160;t=1/math.tan(math.radians(69)/2);M=np.zeros((4,4));M[0,0]=t/(W/H);M[1,1]=t;M[2,2]=-(far+near)/(far-near);M[2,3]=-2*far*near/(far-near);M[3,2]=-1
    return np.ascontiguousarray((M@V).T,dtype='f4')
def render(items,eye,target):
    gl('glClearColor',None,F,F,F,F)(.61,.73,.82,1);depthmask(1);gl('glClear',None,U)(0x4100)
    m=camera(eye,target);uniform(loc,1,0,ptr(m));disable(0x0BE2)
    for vao,ids,n,mat,pos in items:
        if mat==0:bindvao(vao);draw(4,n,0x1405,None)
    depthmask(0);enable(0x0BE2)
    for vao,ids,n,mat,pos in sorted(items,key=lambda x:-np.linalg.norm(x[4]-eye)):
        if mat==1:bindvao(vao);draw(4,n,0x1405,None)
    depthmask(1);disable(0x0BE2);gl('glFinish',None)()
    im=np.empty((H,W,4),'u1');gl('glReadPixels',None,I,I,I,I,U,U,P)(0,0,W,H,0x1908,0x1401,ptr(im));return Image.fromarray(im[::-1,:,:3].copy())
views=[((6.4,1.64,-2.4),(6.4,1.64,-8.4)),((17.35,5.64,-7.3),(23.35,5.64,-7.3)),((42,16,18),(19,3,-10))]
out=Path(sys.argv[4]);out.mkdir(parents=True,exist_ok=True)
for variant,path in zip(['original','near','far'],sys.argv[1:4]):
    items=upload(Path(path))
    for index,(eye,target) in enumerate(views):
        render(items,np.array(eye),np.array(target)).save(out/f'{variant}_{index}.png')
        print('PROXY_IMAGE',variant,index,flush=True)
    for vao,ids,*_ in items:
        gl('glDeleteBuffers',None,I,C.POINTER(U))(3,ids);gl('glDeleteVertexArrays',None,I,C.POINTER(U))(1,C.byref(vao))
report={'renderer':renderer,'unity_runtime_verified':False,'width':W,'height':H,'comparison':[]}
for i in range(3):
    a=np.asarray(Image.open(out/f'original_{i}.png')).astype('i2')
    for v in ('near','far'):
        b=np.asarray(Image.open(out/f'{v}_{i}.png')).astype('i2');d=np.abs(a-b);rmse=float(np.sqrt(np.mean(d.astype('f4')**2)));report['comparison'].append({'view':i,'variant':v,'mean_abs_rgb_255':float(d.mean()),'rmse_rgb_255':rmse,'pixels_max_delta_le_8_pct':float((d.max(2)<=8).mean()*100)})
(out/'proxy_report.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
