// Shared rotating award sculptures, Y up.
#include <cmath>
#include <vector>
#include <random>
#include <algorithm>
using namespace std;
const double pi=acos(-1.);
struct V{
 double x,y,z;
 V operator+(V b)const{return {x+b.x,y+b.y,z+b.z};}
 V operator-(V b)const{return {x-b.x,y-b.y,z-b.z};}
 V operator*(double s)const{return {x*s,y*s,z*s};}
 V unit()const{return *this*(1./sqrt(x*x+y*y+z*z+1e-24));}
 V cross(V a)const{return {y*a.z-z*a.y,z*a.x-x*a.z,x*a.y-y*a.x};}
};
struct Vertex{V p,n; int type;};
vector<Vertex> verts;
vector<int> idx;
template<class F>void patch(int nx,int ny,int m,F f){
 int off=verts.size();
 for(int j=0;j<=ny;j++)for(int i=0;i<=nx;i++){
   double u=double(i)/nx,v=double(j)/ny,h=1e-5;
   V a=f(u+h,v)-f(u-h,v),b=f(u,v+h)-f(u,v-h);
   verts.push_back({f(u,v),a.cross(b).unit(),m});
   if(i&&j){int k=verts.size()-1;idx.insert(idx.end(),{k-nx-2,k-nx-1,k,k-nx-2,k,k-1});}
 }
}
V polar(double a,double r,double y){return {sin(a)*r,y,cos(a)*r};}
void ring(double r,double y,double w,int m=0){
 patch(320,14,m,[=](double u,double v){double t=v*2*pi;return polar(u*2*pi,r+w*cos(t),y+w*sin(t));});
}
void band(double r,double y,double R,double Y,int m=0){
 patch(320,4,m,[=](double u,double v){return polar(u*2*pi,r+v*(R-r),y+(Y-y)*v);});
}
void ell(V c,V a,V b,V d,int m,int sub=16){
 patch(sub,sub/2,m,[=](double u,double v){double p=u*2*pi,t=(v-.5)*pi;
 return c+(a*sin(p)+d*cos(p))*cos(t)+b*sin(t);});
}
void orb(double x,double y,double z,double w,double h,double d,double angle=0,int m=4){
 V a={cos(angle),sin(angle),0},b={-sin(angle),cos(angle),0};
 ell({x,y,z},a*w,b*h,{0,0,d},m,64);
}
void build(int style){
 // Gold rings and lacquer pedestal
 band(.001,-1.08,.605,-1.08,1);band(.605,-1.08,.605,-1.01,1);
 band(.605,-1.01,.58,-.996);band(.58,-.996,.58,-.731,1);
 band(.58,-.731,.54,-.706);band(.54,-.706,.003,-.706,1);
 ring(.584,-.993,.009);ring(.577,-.739,.009);
 ring(.374,-.702,.007);band(.30,-.704,.255,-.665);band(.255,-.665,.006,-.665);
 band(.16,-.665,.073,-.48);ring(.122,-.574,.024);
 if(style==0){ // pigeon in flight
    orb(-.06,.055,0,.585,.332,.25,.39);
    orb(.30,.32,0,.29,.35,.24,-.27);
    orb(.37,.54,0,.245,.247,.244);
    for(double s:{-1.,1.}){
       orb(.466,.58,.215*s,.055,.055,.04,0,1);
       orb(.48,.60,.25*s,.016,.016,.013,0,5);
    }
    patch(60,18,0,[](double u,double v){return V{.545+.28*v,.501-.036*v+.085*(1-v)*cos(u*2*pi),.083*(1-v)*sin(u*2*pi)};});
    for(int i=0;i<4;i++)orb(-.54-.037*i,-.32+.082*i,.024*i,.344,.085,.08,.67-.14*i);
    for(int j=0;j<2;j++)for(int i=0;i<6;i++){
      double k=i*.168+(j?.28:0),r=.425-i*.024;
      orb(-.11-r*sin(.52+k)+.16*j,.112+r*cos(.52+k),j?-.16:.2+.019*i,.104,r+.087,.077,.52+k,j?0:4);
    }
    orb(-.094,-.388,0,.042,.24,.044,-.23);
    orb(.068,-.379,0,.042,.226,.044,-.27);
 }else if(style==1){
    patch(200,100,4,[](double u,double v){
       double a=2*pi*u,b=(v-.5)*pi;
       double x=.853*pow(sin(a),3),y=.049*(13*cos(a)-5*cos(2*a)-2*cos(3*a)-cos(4*a));
       return V{x*cos(b),.286+y*cos(b),.358*sin(b)*(1+.38*abs(x))};
    });
    orb(0,-.504,0,.106,.105,.106);
 }else if(style==2){
    // Hollow fluted coupe, polished lip, long stem
    band(.41,-.664,.084,-.531); ring(.40,-.657,.019);
    band(.054,-.55,.049,.046);ring(.058,-.38,.027);
    orb(0,-.06,0,.104,.13,.104);
    for(int side=0;side<2;side++)patch(320,78,4,[=](double u,double v){
      double a=u*2*pi,r=.626*pow(v,.61)+.009*(1-cos(22*a))*sin(pi*v);
      return polar(a,r,-.033+.765*pow(v,1.9)+side*.039);
    });
    ring(.626,.753,.034,5);ring(.58,.629,.012);
 }else if(style==3){
    // Crescent and suspended five point star
    patch(148,78,4,[](double u,double v){
      double a=-.54+4.31*u,b=2*pi*v,r=.69+.052*cos(a);
      double w=.234*pow(max(0.,sin(pi*u)),.83);
      return V{.21-(r+w*cos(b))*sin(a),.28-(r+w*cos(b))*cos(a),w*1.42*sin(b)};
    });
    for(int i=0;i<5;i++){
       double a=i*2*pi/5+.15;
       orb(.257+.158*sin(a),.33+.158*cos(a),0,.089,.19,.095,-a,5);
    }
    orb(.257,.33,0,.143,.143,.131);
    orb(.6,.65,0,.064,.064,.064,0,5);
    orb(.257,.053,0,.015,.324,.015);
 }else if(style==4){
    auto point=[](double x,double y,double d){
       double X=.772*x*(1+.164*pow(y,4)),Y=.525*y*(1+.266*pow(x,4));
       return V{.96*X-.28*Y,.162+.28*X+.96*Y,d};
    };
    for(double s:{-1.,1.}){
       patch(160,116,4,[=](double u,double v){
          double x=2*u-1,y=2*v-1,q=max(0.,(1-x*x)*(1-y*y));
          double d=.424*pow(q,.49)*(1-.17*exp(-10*(x*x+y*y)));
          d*=1-.22*exp(-pow((abs(x)-.74)/.18,2))*exp(-pow((y-.2*x)/.079,2));
          return point(x,y,s*d);
       });
       for(int i=0;i<2;i++)patch(128,14,0,[=](double u,double v){
         double a=s*(1+.034*cos(v*2*pi)),b=2*u-1;
         return point(i?a:b,i?b:a,.027*sin(v*2*pi));
       });
    }
    orb(-.1,-.481,0,.176,.16,.15);
 }else{
    // tail, dorsal fins, scales and inset eyes
    orb(-.115,.16,0,.695,.37,.242,.3);
    for(double s:{-1.,1.}){
       orb(.644,.39+.161*s,0,.363,.134,.094,.29+.65*s);
       orb(-.51,.115,s*.206,.086,.086,.034,0,1);
       orb(-.528,.14,s*.24,.027,.027,.014,0,5);
       orb(-.736,-.123+s*.035,0,.088,.037,.109,.26);
       orb(.043,.058,.203*s,.231,.094,.067,-.42);
    }
    for(int i=0;i<6;i++)orb(-.223+.083*i,.506+.024*i,0,.063,.18-.017*i,.044,-.64);
    for(int i=0;i<3;i++)orb(-.24+.146*i,.265+.038*i,.206,.066,.121,.033,-.27);
    patch(98,16,0,[](double u,double v){double a=2*pi*v,r=.322+.017*cos(a);return V{-.423+.084*sin(pi*u)+.016*sin(a),.089+r*cos(pi*u),r*.703*sin(pi*u)};});
    orb(-.084,-.386,0,.048,.272,.048,.28);
 }
}

double sq(double x){return x*x;}
double gauss(double x,double w){return exp(-sq(x/w));}
struct P {V p,c;};
vector<P> screen;
extern "C" __declspec(dllexport) void draw(unsigned char* im,int W,int H,double X,double Y,double scale,double angle,double pitch,double t,int style){
 if(verts.empty()){build(style);screen.resize(verts.size());}
 double s=sin(angle),c=cos(angle),C=cos(pitch),S=sin(pitch);
 auto turn=[=](V v)->V{double z=c*v.z-s*v.x;return {c*v.x+s*v.z,C*v.y-S*z,C*z+S*v.y};};
 vector<float> zbuf(W*H,-100);
 int k=0;
 double sweep=.63*sin(t*1.23);
 for(auto vert:verts){
    V p=turn(vert.p),n=turn(vert.n);
    if(n.z<0)n=n*(-1);
    V r=n*(2*n.z)-V{0,0,1};
    double u=atan2(r.x,r.z)+sweep+.15*p.y,v=r.y;
    double light=.09+.11*(.5+.5*sin(4*u))+ .28*max(0.,n.y)+.15*gauss(v+.6,.22);
    light+=.74*gauss(u+.92,.47)+1.38*gauss(u-1.44,.26)+.6*gauss(u-2.69,.38);
    light+=3.6*gauss(u+.68,.104)+2.4*gauss(u+2.16,.168)+2*gauss(u-1.78,.062);
    light+=2.1*gauss(v-.65,.13)+.91*gauss(v+.44,.065)+.48*gauss(v+.91,.12);
    light+=4*gauss(u+.46,.11)*gauss(v-.11,.22);
    if(vert.type==4)light=light*.55+.155+.24*max(0.,n.y);
    if(vert.type==5)light=.38*light+.61;
    double ao=clamp((vert.p.y+.61)*4,.43,1.);
    if(vert.p.y<-.59)ao=.8;
    if(vert.p.y>.18)ao*=.93;
    light*=ao;
    V color={288*(1-exp(-1.40*light)),263*(1-exp(-.775*light)),237*(1-exp(-.279*light))};
    if(vert.type==1)color={7+light*17,6+light*13,10+light*11};
    if(vert.type==5)color={285*(1-exp(-1.62*light)),271*(1-exp(-1.24*light)),259*(1-exp(-.84*light))};
    screen[k++]={{X+scale*p.x,Y-scale*p.y,p.z},color};
 }
 for(size_t i=0;i<idx.size();i+=3){
   auto A=screen[idx[i]],B=screen[idx[i+1]],D=screen[idx[i+2]];
   V o=A.p,a=B.p-o,b=D.p-o;double det=a.x*b.y-b.x*a.y;
   if(abs(det)<1e-7)continue;
   int left=max(0,int(ceil(min({o.x,B.p.x,D.p.x})))),right=min(W-1,int(max({o.x,B.p.x,D.p.x})));
   int top=max(0,int(ceil(min({o.y,B.p.y,D.p.y})))),bottom=min(H-1,int(max({o.y,B.p.y,D.p.y})));
   for(int y=top;y<=bottom;y++)for(int x=left;x<=right;x++){
       double f=((x-o.x)*b.y-(y-o.y)*b.x)/det,g=((y-o.y)*a.x-(x-o.x)*a.y)/det;
       if(f<-.00001||g<-.00001||f+g>1.00001)continue;
       double z=o.z+f*a.z+g*b.z;
       int q=y*W+x;
       if(z<=zbuf[q])continue;
       zbuf[q]=z;
       V rgb=A.c*(1-f-g)+B.c*f+D.c*g;
       im[q*4]=min(255.,rgb.x);im[q*4+1]=min(255.,rgb.y);im[q*4+2]=min(255.,rgb.z);im[q*4+3]=255;
   }
 }
}