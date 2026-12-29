/* MODE2/2352 Form 1 EDC/ECC regeneration (standard CD-ROM XA algorithm). */
typedef unsigned char u8; typedef unsigned int u32;
static u8 F[256],Bk[256]; static u32 E[256]; static int init;
static void tab(void){for(u32 i=0;i<256;i++){u32 j=(i<<1)^(i&0x80?0x11D:0);F[i]=j;Bk[i^j]=i;u32 e=i;for(int k=0;k<8;k++)e=(e>>1)^(e&1?0xD8018001u:0);E[i]=e;}init=1;}
static void blk(u8*s,u32 maj,u32 mnr,u32 mm,u32 mi,u8*d){u32 sz=maj*mnr;for(u32 m=0;m<maj;m++){u32 i=(m>>1)*mm+(m&1);u8 a=0,b=0;for(u32 n=0;n<mnr;n++){u8 t=s[i];i+=mi;if(i>=sz)i-=sz;a^=t;b^=t;a=F[a];}a=Bk[F[a]^b];d[m]=a;d[m+maj]=a^b;}}
__declspec(dllexport) void fix(u8*s){if(!init)tab();u32 e=0;for(int i=0;i<0x808;i++)e=(e>>8)^E[(e^s[0x10+i])&255];for(int i=0;i<4;i++)s[0x818+i]=e>>(8*i);
 u8 h[4];for(int i=0;i<4;i++){h[i]=s[12+i];s[12+i]=0;}blk(s+12,86,24,2,86,s+0x81C);blk(s+12,52,43,86,88,s+0x8C8);for(int i=0;i<4;i++)s[12+i]=h[i];}
