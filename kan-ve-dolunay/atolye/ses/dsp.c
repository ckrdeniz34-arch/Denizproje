// Ses atölyesi: hız isteyen döngüler (Python'dan ctypes ile çağrılır)
#include <math.h>
#include <stdlib.h>
#include <string.h>
#define PI 3.14159265358979323846
// zamana göre değişen durum süzgeci. kip 0 alçak, 1 bant (tepe 1), 2 yüksek
void svf(const double*x,const double*fc,const double*q,int n,double sr,int kip,double*y){
  double a=0,b=0; for(int i=0;i<n;i++){ double f=fc[i]; if(f>sr*.47)f=sr*.47; if(f<5)f=5; double g=tan(PI*f/sr),k=1/q[i],a1=1/(1+g*(g+k)),a2=g*a1,a3=g*a2; double v3=x[i]-b,v1=a1*a+a2*v3,v2=b+a2*a+a3*v3; a=2*v1-a; b=2*v2-b; y[i]= kip==0?v2: kip==1?v1*k: x[i]-k*v1-v2; }
}
// tel: genişletilmiş Karplus-Strong. f: örnek başına frekans, y: çıktı (üstüne ekler)
// t0: temel sesin sönüm süresi (T60), t1: 4 kHz sönümü, b: vuruş yeri, w: mızrap yumuşaklığı (kHz), gur: gürültü payı, dsp: sertlik (0-0.6), M: tüm geçiren sayısı
static double fz(double w,double a){ return atan2(a*sin(w),1-a*cos(w))/w; }
void ks(double*y,int n,double sr,const double*f,double vel,double t0,double t1,double b,double w,double gur,double disp,int M,const double*son,unsigned seed){
  double f0=f[0],w0=2*PI*f0/sr,wh=2*PI*4000/sr; if(f0>3000)wh=w0*1.5; double lo=0,hi=.97,a=0; double hedef=pow(10,-3/f0*(1/t1-1/t0));
  for(int i=0;i<40;i++){ a=(lo+hi)/2; double c=(1-a),h0=c/sqrt(1-2*a*cos(w0)+a*a),h1=c/sqrt(1-2*a*cos(wh)+a*a); if(h1/h0>hedef)lo=a; else hi=a; }
  double h0=(1-a)/sqrt(1-2*a*cos(w0)+a*a),g=pow(10,-3/(f0*t0))/h0; if(g*1.0>0.99995)g=0.99995;
  double apd=0; if(M>0){ double c=disp; apd=-1*( atan2(-sin(w0),c+cos(w0)) - atan2(-c*sin(w0),1+c*cos(w0)) )/w0*M; }
  double pdl=fz(w0,a); int N=(int)(sr/f0*1.6)+64; double*d=calloc(N,sizeof(double)); double*ex; int P=(int)(sr/f0+.5); ex=calloc(P+8,sizeof(double));
  // ilk biçim: köprüdeki kuvvet = darbe dalgası (b oranında), mızrap genişliğiyle yumuşar
  for(int i=0;i<P;i++) ex[i]= i<b*P ? (1-b) : -b; 
  double ap=exp(-2*PI*w*1000/sr),s=0; for(int t=0;t<2;t++) for(int i=0;i<P;i++){ s=ex[i]*(1-ap)+s*ap; if(t)ex[i]=s; } s=0; for(int t=0;t<2;t++) for(int i=0;i<P;i++){ s=ex[i]*(1-ap)+s*ap; if(t)ex[i]=s; }
  unsigned r=seed*2654435761u+12345; double lp=0; for(int i=0;i<P;i++){ r=r*1664525u+1013904223u; double z=(r>>8)/8388608.0-1; lp+= (z-lp)*(1-ap); ex[i]+=lp*gur; }
  int wi=0; double z1=0,apz[16]={0},apx[16]={0}; 
  for(int i=0;i<n;i++){ double fi=f[i],D=sr/fi-pdl-apd; double rp=wi-D; while(rp<0)rp+=N; int k=(int)floor(rp); double u=rp-k; double x0=d[(k+N-1)%N],x1=d[k%N],x2=d[(k+1)%N],x3=d[(k+2)%N];
    double v = x0*(-u*(u-1)*(u-2)/6)+x1*((u+1)*(u-1)*(u-2)/2)+x2*(-(u+1)*u*(u-2)/2)+x3*((u+1)*u*(u-1)/6);
    z1=(1-a)*v+a*z1; double o=z1*g*(son?son[i]:1); for(int m=0;m<M;m++){ double t=disp*o+apx[m]-disp*apz[m]; apx[m]=o; apz[m]=t; o=t; }
    if(i<P) o+=ex[i]*vel; d[wi]=o; y[i]+=o; wi++; if(wi>=N)wi=0; }
  free(d); free(ex);
}
// toplamalı sentez: temel f0 (örnek başına), K harmonik, genlik A[k*F+j] F kare (eşit aralık), oran[k] frekans çarpanı
void topla(double*y,int n,double sr,const double*f0,const double*A,int K,int F,const double*oran,const double*faz){
  for(int k=0;k<K;k++){ double p=faz[k],r=oran[k]*2*PI/sr; const double*a=A+(long)k*F; double fs=(double)(F-1)/(n>1?n-1:1); double pos=0; double nyq=sr*.46;
    for(int i=0;i<n;i++){ int j=(int)pos; if(j>F-2)j=F-2; double u=pos-j,g=a[j]*(1-u)+a[j+1]*u; pos+=fs; p+=f0[i]*r; if(p>PI)p-=2*PI; double fk=f0[i]*oran[k]; if(g>1e-7&&fk<nyq) y[i]+=g*sin(p); } }
}
// kipler: sönen sinüsler (cam, metal, taş, tahta). bas: başlama örneği
void kip(double*y,int n,double sr,const double*f,const double*t60,const double*a,const double*fz0,const double*kay,int K){
  for(int k=0;k<K;k++){ double g=a[k],d=pow(10,-3/(t60[k]*sr)),p=fz0[k],fk=f[k],ky=kay[k],kd=pow(10,-3/(0.06*sr)); double e=ky; for(int i=0;i<n;i++){ y[i]+=g*sin(p); p+=2*PI*fk*(1+e)/sr; if(p>PI)p-=2*PI; e*=kd; g*=d; if(g<1e-6&&g>-1e-6)break; } }
}
// bir kutuplu izleyici: yükselme ve düşme katsayıları ayrı (sınırlayıcı, sıkıştırıcı için)
void izle(const double*x,int n,double ka,double kr,double*y){ double s=0; for(int i=0;i<n;i++){ double v=fabs(x[i]); s+=(v-s)*(v>s?ka:kr); y[i]=s; } }
// gırtlak: jitter, titreme ve alt harmonikli ses teli darbesi (hırlama, kükreme)
void girtlak(double*y,int n,double sr,const double*f0,const double*ac,double jit,double shim,double alt,unsigned seed){
  unsigned r=seed*2654435761u+99; double p=1,per=1,amp=1; int say=0; double lp=0;
  for(int i=0;i<n;i++){ if(p>=1){ p-=1; r=r*1664525u+1013904223u; double z=(r>>8)/8388608.0-1; lp=lp*.6+z*.4; per=1+jit*lp; r=r*1664525u+1013904223u; double z2=(r>>8)/8388608.0-1; say++; amp=(1+shim*z2)*((say&1)?1:1-alt)*((say%3)?1:1-alt*.5); }
    double o=ac[i]; if(o<.05)o=.05; double t=p/o; double v= t<1 ? (t*t*(3-4*t+0*t)) : 0; // yavaş açılır, sert kapanır
    double tv= t<1? (6*t-12*t*t) : 0; y[i]=tv*amp; (void)v; p+=f0[i]/sr*per; }
}
// yaylı tel: iki gecikme hattı + sürtünme eğrisi (McIntyre-Woodhouse / STK "Bowed" düzeni), yayda reçine gürültüsü
static double oku_(const double*d,int N,int wi,double D){ double rp=wi-D; while(rp<0)rp+=N; int k=(int)rp; double u=rp-k; double x0=d[(k+N-1)%N],x1=d[k%N],x2=d[(k+1)%N],x3=d[(k+2)%N]; return x0*(-u*(u-1)*(u-2)/6)+x1*((u+1)*(u-1)*(u-2)/2)+x2*(-(u+1)*u*(u-2)/2)+x3*((u+1)*u*(u-1)/6); }
void yay_(double*y,int n,double sr,const double*f,const double*vb,const double*bas,const double*beta,double kay,double kaz,double gur,double duz,unsigned seed){
  int N=8192; double*a=calloc(N,8),*b=calloc(N,8); int w=0; double lp=0,nl=0,ng=0; unsigned r=seed*2654435761u+7; double son=0;
  for(int i=0;i<n;i++){ double T=sr/f[i]-duz; double Db=T*beta[i],Dn=T-Db; if(Db<2)Db=2; double xb=oku_(a,N,w,Db),xn=oku_(b,N,w,Dn);
    lp=(1-kay)*xb*kaz+kay*lp; double br=-lp,nr=-xn*.995,sv=br+nr; r=r*1664525u+1013904223u; double z=(r>>8)/8388608.0-1; nl+=.35*(z-nl); ng+=.002*(z-ng); double v=vb[i]*(1+gur*nl+gur*6*ng); double dv=v-sv; double s=fabs(dv*bas[i])+.75; s=1/(s*s*s*s); if(s>.98)s=.98; if(s<.01)s=.01; double nv=dv*s;
    b[w]=br+nv; a[w]=nr+nv; son=xb; y[i]=son; w++; if(w>=N)w=0; }
  free(a); free(b); }
