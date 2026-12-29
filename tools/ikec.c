/* Compressor (optimal parse) and decompressor for the 9D 89 'ike' LZ. Offsets 1..0x2000 (2-byte short form 2..0x900), lengths 2..272. */
#include <stdlib.h>
#include <string.h>
typedef unsigned char u8;
static u8*O;static int op,wp,nb;static unsigned acc;
static void bit(int b){acc|=(b&1)<<nb;if(++nb==16){O[wp]=acc;O[wp+1]=acc>>8;wp=op;op+=2;acc=0;nb=0;}}
static int offbits(int d){return d<=0x200?2:d<=0x400?3:d<=0x800?5:d<=0x1000?7:8;}
static int lenbits(int n){return n<=6?n-2:n<=8?6:n<=16?9:14;} /* 17+ : 6 bits + byte */
static int cost(int d,int n){ if(n==2) return d==1||d>0x900?1<<20: 2+8+(d<=0x100?1:4); return 2+8+offbits(d)+lenbits(n);}
static void emit(int d,int n){
 bit(0);
 if(n==2){bit(0); if(d<=0x100){O[op++]=0x100-d;bit(0);} else {int e=d-0x101;O[op++]=0xff-(e&0xff);bit(1);e>>=8;bit(!(e&4));bit(!(e&2));bit(!(e&1));}return;}
 bit(1); int e=d-1; O[op++]=0xff-(e&0xff); int h=e>>8;
 if(h<2){bit(!h);bit(1);} 
 else if(h<4){h-=2;bit(!h);bit(0);bit(1);}
 else if(h<8){h-=4;bit(!(h>>1));bit(0);bit(0);bit(!(h&1));bit(1);}
 else if(h<16){h-=8;bit(!(h>>2));bit(0);bit(0);bit(!(h>>1&1));bit(0);bit(!(h&1));bit(1);}
 else {h-=16;bit(!(h>>3));bit(0);bit(0);bit(!(h>>2&1));bit(0);bit(!(h>>1&1));bit(0);bit(!(h&1));}
 if(n<=6){for(int k=3;k<n;k++)bit(0);bit(1);}
 else if(n<=8){for(int k=0;k<4;k++)bit(0);bit(1);bit(n==8);}
 else if(n>16){for(int k=0;k<5;k++)bit(0);bit(1);O[op++]=n-17;}
 else{for(int k=0;k<6;k++)bit(0);int v=n-9;bit(v>>2);bit(v>>1&1);bit(v&1);}
}
__declspec(dllexport) int ikec(const u8*s,int n,u8*out,int depth){
 int*c=malloc((n+300)*4),*bd=calloc(n+1,4),*bl=calloc(n+1,4),*pv=malloc((n+1)*4),*hd=malloc(65536*4);
 int*nx=malloc((n+1)*4); memset(hd,-1,65536*4);
 for(int i=0;i+1<n;i++){int h=s[i]|s[i+1]<<8;pv[i]=hd[h];hd[h]=i;}
 c[n]=0;
 for(int i=n-1;i>=0;i--){c[i]=c[i+1]+9;bl[i]=1; if(i+1>=n)continue;
  int best=1,mx=n-i>272?272:n-i,dp=depth,lastcls=0;
  for(int p=pv[i];p>=0&&i-p<=0x2000&&dp--;p=pv[p]){int d=i-p,l=2;while(l<mx&&s[p+l]==s[i+l])l++;
   int cls=offbits(d)*2+(d>0x100); 
   if(l>best||cls!=lastcls){ int from=cls!=lastcls&&0?2:(best<2?2:best+1); if(d>0x100&&best<2)from=2; if(best>=2&&from>best+1)from=best+1; if(d<=0x100&&d>1&&best==0)from=2;
     for(int k=from;k<=l;k++){int q=cost(d,k)+c[i+k];if(q<c[i]){c[i]=q;bl[i]=k;bd[i]=d;}}
     if(l>best)best=l; lastcls=cls;}
   if(best==mx)break;}
 }
 O=out;memset(out,0,13);out[0]=0x9d;out[1]=0x89;memcpy(out+2,"ike",3);out[10]=(n>>16)<<2;out[11]=n;out[12]=n>>8;
 wp=13;op=15;nb=0;acc=0;
 for(int i=0;i<n;){if(bl[i]<2){bit(1);O[op++]=s[i++];}else{emit(bd[i],bl[i]);i+=bl[i];}}
 bit(0);bit(0);O[op++]=0xff;bit(0);bit(0);
 O[wp]=acc;O[wp+1]=acc>>8; free(c);free(bd);free(bl);free(pv);free(hd);free(nx);return op;}

/* Decompressor, written from the format above. Returns the output size, or -1 on damaged data. */
static const u8*S;static int sp,sn,fn;static unsigned fl;
static int byte_(void){return sp<sn?S[sp++]:(sp++,0);}
static void word(void){fl=byte_();fl|=byte_()<<8;fn=0;}
static int get(void){int b=fl&1;fl>>=1;if(++fn==16)word();return b;}
__declspec(dllexport) int iked(const u8*s,int n,u8*out,int cap){
 int o=0;S=s;sn=n;sp=13;word();
 for(;;){
  if(sp>n+4)return -1;
  if(get()){if(o>=cap)return -1;out[o++]=byte_();continue;}
  int d,l;
  if(!get()){                                   /* two bytes */
   int e=0xff-byte_();l=2;
   if(!get()){d=e+1;if(d==1){if(get())continue;return o;}}   /* distance 1 is the end mark; a set bit after it only pads */
   else{int h=!get();h=h*2+!get();h=h*2+!get();d=(h<<8|e)+0x101;}
  }else{                                        /* three bytes or more */
   int e=0xff-byte_(),h=!get();
   if(!get()){
    if(get())h+=2;
    else{h=h*2+!get();if(get())h+=4;else{h=h*2+!get();if(get())h+=8;else{h=h*2+!get();h+=16;}}}
   }
   d=(h<<8|e)+1;
   for(l=3;l<7&&!get();l++);
   if(l==7){if(get())l=7+get();else if(get())l=17+byte_();else{l=get();l=l*2+get();l=l*2+get();l+=9;}}
  }
  if(d>o||o+l>cap)return -1;
  while(l--){out[o]=out[o-d];o++;}
 }}
