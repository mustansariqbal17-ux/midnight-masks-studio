"""Instanced 3D stage, with procedural meshes and directional light."""
import moderngl as gl,numpy as np
from math import sin,cos,pi,sqrt
from PIL import Image
from functools import lru_cache
@lru_cache(None)
def rgb(c):return tuple(v/255 for v in bytes.fromhex(c))
def unit(a):return a/max(np.linalg.norm(a),1e-8)
def mesh(kind):
    v=[]
    def quad(a,b,c,d):v.extend([a,b,c,c,d,a])
    if kind=='box':
        for i in range(3):
            for k in (-1,1):
                quad(*(tuple(np.roll([k,y,z],i))+tuple(np.roll([k,0,0],i)) for y,z in [(-1,-1),(1,-1),(1,1),(-1,1)]))
    else:
        n=24 if kind=='ball' else 12
        def point(i,j):
            a=i*pi*2/n;b=j*pi/14-pi/2
            if kind=='ball':
                p=(cos(a)*cos(b),sin(b),sin(a)*cos(b))
                return p+p
            return (cos(a),j*2-1,sin(a),cos(a),0,sin(a))
        for i in range(n):
            for j in range(14 if kind=='ball' else 1):quad(point(i,j),point(i+1,j),point(i+1,j+1),point(i,j+1))
    return np.array(v,'f4')
class Stage:
    def __init__(self,w=1080):
        c=self.c=gl.create_standalone_context()
        self.size=(w,w*16//9)
        self.f=c.simple_framebuffer(self.size,components=4,samples=4)
        self.out=c.simple_framebuffer(self.size,components=4)
        self.prog=c.program(vertex_shader="""#version 330
        in vec3 p,n,x,y,z,o,col;
        uniform mat4 vp;
        uniform vec3 eye;
        uniform int shade;
        out vec3 color;
        void main(){
          mat3 m=mat3(x,y,z);
          vec3 a=m*p+o;
          vec3 N=normalize(transpose(inverse(m))*n);
          vec3 L=normalize(vec3(-.54,1,.31));
          float d=length(eye-a);
          float rim=pow(1.-abs(dot(N,normalize(eye-a))),3.);
          color=col*(vec3(.67,.70,.81)+vec3(.46,.40,.29)*max(dot(N,L),0.)+.1*N.y)+rim*vec3(.1,.07,.03);
          if(shade==1){a-=L*(a.y-.009)/L.y;color=vec3(.46,.19,.21);}
          color=mix(color,vec3(.75,.88,1.),smoothstep(7.,65.,d)*.72);
          gl_Position=vp*vec4(a,1.);
        }""",fragment_shader="""#version 330
        in vec3 color;
        out vec4 frag;
        void main(){frag=vec4(color,1.);}
        """)
        self.va={};self.batch={}
        for kind in ['box','ball','rod']:
            buf=c.buffer(reserve=15000*60)
            self.va[kind]=(buf,c.vertex_array(self.prog,[(c.buffer(mesh(kind)),'3f 3f','p','n'),(buf,'3f 3f 3f 3f 3f /i','x','y','z','o','col')]))
            self.batch[kind]=[]
    def shape(self,k,p,r,c,a=0):
        x,y,z=r;h=cos(a);s=sin(a)
        self.batch[k].append((x*h,0,-x*s,0,y,0,z*s,0,z*h,*p,*rgb(c)))
    def box(self,*a):self.shape('box',*a)
    def ball(self,*a):self.shape('ball',*a)
    def rod(self,p,q,r,c):
        a,b,d=[(v-u)*.5 for u,v in zip(p,q)]
        l=sqrt(a*a+d*d)
        if l<1e-7:x,z=r,0
        else:x,z=r*d/l,-r*a/l
        h=sqrt(l*l+b*b)
        if h<1e-6:return
        self.batch['rod'].append((x,0,z,a,b,d,-z*b/h,(z*a-x*d)/h,x*b/h,*[(u+v)*.5 for u,v in zip(p,q)],*rgb(c)))
    def flush(self,shadow=False):
        for k,rows in self.batch.items():
            if not rows:continue
            buf,vao=self.va[k];buf.write(np.asarray(rows,'f4'))
            if shadow:
                self.prog['shade']=1;vao.render(instances=len(rows));self.prog['shade']=0
            vao.render(instances=len(rows));rows.clear()
    def begin(self,eye,target,focal):
        self.f.use();self.f.clear(.38,.77,.97);self.c.enable(gl.DEPTH_TEST)
        a=unit(np.subtract(eye,target));b=unit(np.cross([0,1,0],a));d=np.cross(a,b)
        m=np.eye(4);m[:3,:3]=[b,d,a];m[:3,3]=-m[:3,:3]@eye
        proj=np.array([[focal*16/9,0,0,0],[0,focal,0,0],[0,0,-1.002,-.16],[0,0,-1,0]])
        self.prog['vp'].write((proj@m).T.astype('f4').tobytes());self.prog['eye']=eye
    def end(self):
        self.flush(True)
        self.c.copy_framebuffer(self.out,self.f)
        return Image.frombytes('RGB',self.size,self.out.read(components=3,alignment=1),'raw','RGB',0,-1)
