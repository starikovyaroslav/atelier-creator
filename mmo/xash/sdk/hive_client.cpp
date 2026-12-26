#include "hud.h"
#include "cl_util.h"
#include "const.h"
#include "entity_types.h"
#include "ref_params.h"
#include "hive_client.h"
#include "hive_atrium_fx_layout.h"
#include "hive_authority_shafts_layout.h"
#include "r_studioint.h"
#include "r_efx.h"
#include "event_api.h"
#include "pmtrace.h"
#include "pm_defs.h"
#include "triangleapi.h"
extern engine_studio_api_t IEngineStudio;
#include <cmath>
#include <algorithm>
#include <cstdlib>
#include <cstring>
#include <cstdio>

// The client cannot authorize gameplay or rewards. It renders snapshots
// validated by the existing Hive server. Commands are local renderer commands.
namespace {
constexpr int kDynamic=48,kSlots=96; // independent persistent decorative model slots.
struct Actor {
    bool present=false;
    char model[64]={};
    float position[3]={},yaw=0,pitch=0;
    float phase=-1,rate=0,sampleTime=0;
    int sequence=0;
};
struct Frame {
    Actor actors[kSlots];
    float origin[3]={},angles[3]={};
};
Frame staged,active;
Actor staticActors[kSlots-kDynamic]={};
bool enabled=false,collecting=false,nativeActors=false;
bool atmosphere=false,sectorPower=false,ambientParticles=false;
float lastSteam=0;
bool labEnabled=false,labLightRight=false,labMaterialLighting=false,atriumLighting=false;
bool chapterMode=false;
bool npcProbe=false;float npcProbeAt=-100;
bool shiftFxMode=false,shiftFxEnabled=false,reconstructionFx=false,reconstructionFogActive=false;
struct ChapterLamp{bool present=false;float origin[3]={};float radius=0;unsigned char rgb[3]={};};
ChapterLamp chapterLamps[8];float chapterLightLastReport=-100;
bool arrivalLookMode=false,arrivalLookEnabled=false;float arrivalLookAfter=0;
float lastLabTelemetry=-1;
float cameraReportTime=-100;
bool storyThirdPerson=false;
float localActorPos[3]={},localActorYaw=0,localActorSpeed=0,localActorPhase=0,cameraDistance=0;
int localActorSequence=0;bool localActorGround=true;float localActorLandAt=-100.f;
float labFrameMs[120]={};int labFrameCount=0;
float labEye[3]={},labAngles[3]={};
constexpr int kMaxAtriumPuffs=36;
struct AtriumPuff { float born=-100,life=0,origin[3]={},vel[3]={},scale=1; };
AtriumPuff puffs[kMaxAtriumPuffs];
cl_entity_t puffEntities[kMaxAtriumPuffs]={};
model_t *steamModel=nullptr;
model_t *authorityScatterModel=nullptr;int authorityScatterIndex=0;bool authorityScatterAttempted=false;
int steamIndex=0;
bool steamAttempted=false,atriumFxEnabled=true,atriumParticlesEnabled=true;
float fxLastEmit[3]={-100,-100,-100},fxLastDust=-100,fxLastReport=-100,fxClock=-100;
int fxDustCount=0,fxLightCount=0;
model_t *permitModel=nullptr;int permitIndex=0;
cl_entity_t permitEntity={};
float permitStart=0,permitUntil=0;
bool permitAttempted=false,permitRendered=false;
void resetPermit(){permitModel=nullptr;permitIndex=0;permitAttempted=false;permitRendered=false;permitStart=permitUntil=0;permitEntity=cl_entity_t{};}

const float* renderEye(){return enabled?active.origin:labEye;}
float distanceSquared(const float* a,const float* b){float d=0;for(int i=0;i<3;i++){float v=a[i]-b[i];d+=v*v;}return d;}
void resetAtriumFx(){
    for(auto &p:puffs)p=AtriumPuff();
    for(float &t:fxLastEmit)t=-100;
    fxLastDust=fxLastReport=fxClock=-100;fxDustCount=fxLightCount=0;
    steamModel=nullptr;steamIndex=0;steamAttempted=false;authorityScatterModel=nullptr;authorityScatterIndex=0;authorityScatterAttempted=false;atriumFxEnabled=true;atriumParticlesEnabled=true;
}
cl_entity_t visible[kSlots]={};
char loadedName[kSlots][64]={};
float actorRenderTime[kSlots]={};
unsigned actorPhaseMask[kSlots]={};
bool number(const char *text,float &value) {
    char *end=nullptr;
    const float n=std::strtof(text,&end);
    if(!text[0]||!end||*end||!std::isfinite(n)||n < -8192 || n > 8192)return false;
    value=n;return true;
}
bool ident(const char *name) {
    const size_t len=std::strlen(name);
    if(!len||len>40)return false;
    for(size_t i=0;i<len;i++)if(!((name[i]>='a'&&name[i]<='z')||(name[i]>='0'&&name[i]<='9')||name[i]=='_'))return false;
    return true;
}
const char *arg(int n){return gEngfuncs.Cmd_Argv(n);}
template<class... A> void hiveTelemetry(const char* format,A... args){
#if defined(__EMSCRIPTEN__)
    std::printf(format,args...);std::fflush(stdout);
#else
    gEngfuncs.Con_Printf(format,args...);
#endif
}

void cameraMode(){if(!labEnabled||gEngfuncs.Cmd_Argc()!=2)return;storyThirdPerson=std::strcmp(arg(1),"1")==0;}
void ping(){gEngfuncs.Con_Printf("HIVE_RENDER_BRIDGE_V1\n");}
void begin(){staged=Frame();collecting=true;}
void actorTo(bool persistent){
    const int argc=gEngfuncs.Cmd_Argc();
    if((!persistent&&!collecting)||(argc!=8&&(persistent||argc!=10)))return;
    float rawSlot,x,y,z,yaw,sequence;
    if(!number(arg(1),rawSlot)||!ident(arg(2))||!number(arg(3),x)||!number(arg(4),y)||!number(arg(5),z)||!number(arg(6),yaw)||!number(arg(7),sequence))return;
    const int slot=static_cast<int>(rawSlot),seq=static_cast<int>(sequence);
    if(slot<0||slot>=(persistent?kSlots-kDynamic:kDynamic)||rawSlot!=slot||seq<0||seq>16||sequence!=seq)return;
    float phase=-1,rate=0;
    if(argc==10&&(!number(arg(8),phase)||!number(arg(9),rate)||phase<0||phase>1||rate<0||rate>4))return;
    Actor &a=persistent?staticActors[slot]:staged.actors[slot];a.present=true;
    std::snprintf(a.model,sizeof(a.model),"models/hive/%s.mdl",arg(2));
    a.position[0]=x;a.position[1]=y;a.position[2]=z;a.yaw=yaw;a.pitch=0;a.sequence=seq;a.phase=phase;a.rate=rate;a.sampleTime=gEngfuncs.GetClientTime();
}
void actor(){actorTo(false);}
void staticActor(){actorTo(true);}
void wormActor(){
    if(!chapterMode||!collecting||gEngfuncs.Cmd_Argc()!=8)return;
    const char *model=arg(2);
    if(std::strcmp(model,"arrakis_worm_head")&&std::strcmp(model,"arrakis_worm_body"))return;
    float f[6];if(!number(arg(1),f[0]))return;
    for(int i=1;i<6;i++)if(!number(arg(i+2),f[i]))return;
    const int slot=static_cast<int>(f[0]);if(slot<16||slot>=32||slot!=f[0]||f[5]<-90||f[5]>90)return;
    Actor &a=staged.actors[slot];a.present=true;
    std::snprintf(a.model,sizeof(a.model),"models/hive/%s.mdl",model);
    for(int i=0;i<3;i++)a.position[i]=f[i+1];
    a.yaw=f[4];a.pitch=f[5];a.sequence=0;a.phase=0;a.rate=0;a.sampleTime=gEngfuncs.GetClientTime();
}
void camera(){
    if(!collecting||gEngfuncs.Cmd_Argc()!=6)return;
    for(int i=0;i<3;i++)if(!number(arg(i+1),staged.origin[i]))return;
    if(!number(arg(4),staged.angles[0])||!number(arg(5),staged.angles[1]))return;
    staged.angles[2]=0;
}
void commit(){if(!collecting)return;active=staged;collecting=false;enabled=true;nativeActors=false;}
void nativeCommit(){if(!collecting||!labEnabled)return;active=staged;collecting=false;enabled=false;nativeActors=true;}
void npcProbeMode(){if(chapterMode&&gEngfuncs.Cmd_Argc()==2){npcProbe=std::strcmp(arg(1),"1")==0;npcProbeAt=-100;}}
void shiftGate(){if(labEnabled&&chapterMode)gEngfuncs.pfnServerCmd("hive_shift_gate_open");}
void arrivalGate(){if(labEnabled&&atriumLighting)gEngfuncs.pfnServerCmd("hive_arrival_gate_open");}
void arrivalLook(){
    if(!labEnabled||(!atriumLighting&&!chapterMode)||gEngfuncs.Cmd_Argc()!=2)return;
    float value;if(!number(arg(1),value)||(value!=0&&value!=1))return;
    arrivalLookMode=true;arrivalLookEnabled=value==1;
    arrivalLookAfter=arrivalLookEnabled?gEngfuncs.GetClientTime()+.15f:0;
    gEngfuncs.Con_Printf("HIVE_ARRIVAL_LOOK %d\n",arrivalLookEnabled?1:0);
}
void arrivalLiftStart(){if(labEnabled&&atriumLighting)gEngfuncs.pfnServerCmd("hive_arrival_lift_start");}
void arrivalLiftSample(){if(labEnabled&&atriumLighting)gEngfuncs.pfnServerCmd("hive_arrival_lift_sample");}
void arrivalCameraUpdate(){
    // Same native cinematic camera as hive_commit, without resetting
    // resident snapshots for every server-position telemetry sample.
    if(!labEnabled||(!atriumLighting&&!chapterMode)||!enabled||collecting||gEngfuncs.Cmd_Argc()!=6)return;
    float view[5];for(int i=0;i<5;i++)if(!number(arg(i+1),view[i]))return;
    if(view[3]<-89||view[3]>89||view[4]<-360||view[4]>360)return;
    for(int i=0;i<3;i++)active.origin[i]=view[i];
    active.angles[0]=view[3];active.angles[1]=view[4];active.angles[2]=0;
}

void setAtmosphere(){
    if(gEngfuncs.Cmd_Argc()!=3)return;
    float power,particles;if(!number(arg(1),power)||!number(arg(2),particles))return;
    atmosphere=true;sectorPower=power==1;ambientParticles=particles==1;
    gEngfuncs.Con_Printf("HIVE_ATMOSPHERE power=%d particles=%d\n",sectorPower?1:0,ambientParticles?1:0);
}
void steamParticle(particle_t *p,float dt){
    if(!p||dt<=0||dt>.25f)return;
    for(int k=0;k<3;k++)p->org[k]+=p->vel[k]*dt;
}
void drawAtmosphere(){
    if(!atmosphere||!gEngfuncs.pEfxAPI)return;
    const float now=gEngfuncs.GetClientTime();
    const float lamps[4][3]={{180,900,105},{-180,900,105},{180,1224,105},{-180,1224,105}};
    for(int i=0;i<4;i++){
        const float dx=lamps[i][0]-active.origin[0],dy=lamps[i][1]-active.origin[1];
        if(dx*dx+dy*dy>1000*1000)continue;
        dlight_t *dl=gEngfuncs.pEfxAPI->CL_AllocDlight(9100+i);if(!dl)continue;
        for(int k=0;k<3;k++)dl->origin[k]=lamps[i][k];
        dl->radius=sectorPower?240.0f:95.0f;dl->color.r=sectorPower?82:175;dl->color.g=sectorPower?205:45;dl->color.b=sectorPower?175:24;
        dl->die=now+.2f;dl->decay=0;dl->minlight=0;
    }
    if(!ambientParticles||now-lastSteam<.18f)return;
    lastSteam=now;
    for(int side=-1;side<=1;side+=2){
       const float x=side*158.0f,y=1100.0f,dx=x-active.origin[0],dy=y-active.origin[1];
       if(dx*dx+dy*dy>520*520)continue;
       particle_t *p=gEngfuncs.pEfxAPI->R_AllocParticle(steamParticle);if(!p)continue;
       p->type=pt_clientcustom;p->org[0]=x+gEngfuncs.pfnRandomFloat(-12,12);p->org[1]=y+gEngfuncs.pfnRandomFloat(-12,12);p->org[2]=22;
       p->vel[0]=gEngfuncs.pfnRandomFloat(-9,9);p->vel[1]=gEngfuncs.pfnRandomFloat(-6,6);p->vel[2]=gEngfuncs.pfnRandomFloat(18,36);
       p->color=gEngfuncs.pEfxAPI->R_LookupColor(132,143,140);gEngfuncs.pEfxAPI->R_GetPackedColor(&p->packedColor,p->color);p->die=now+1.7f;
    }
}
void labEnable(){chapterMode=false;labEnabled=true;labMaterialLighting=true;atriumLighting=false;lastLabTelemetry=-1;labFrameCount=0;gEngfuncs.Con_Printf("HIVE_LAB_ENABLED\n");}
void spaceEnable(){chapterMode=false;labEnabled=true;labMaterialLighting=false;atriumLighting=true;resetAtriumFx();resetPermit();lastLabTelemetry=-1;labFrameCount=0;gEngfuncs.Con_Printf("HIVE_SPACE_ENABLED\n");}
void reconstructionFog(bool active){
    if(!gEngfuncs.pTriAPI)return;
    if(!active&&!reconstructionFogActive)return;
    // Existing Xash TriAPI linear fog (not a CSS filter or generated scene).
    // The distance starts beyond the near NPC interaction lane.
    float colour[3]={34.f,45.f,46.f};
    gEngfuncs.pTriAPI->FogParams(0.f,0);
    gEngfuncs.pTriAPI->Fog(colour,310.f,1900.f,active?1:0);
    if(active!=reconstructionFogActive)hiveTelemetry("HIVE_RECONSTRUCTION_FOG %d\n",active?1:0);
    reconstructionFogActive=active;
}
void reconstructionFxControl(){if(!chapterMode||gEngfuncs.Cmd_Argc()!=2)return;float x;if(!number(arg(1),x)||(x!=0&&x!=1))return;reconstructionFx=x!=0;if(!reconstructionFx)reconstructionFog(false);hiveTelemetry("HIVE_RECONSTRUCTION_FX %d\n",reconstructionFx?1:0);}
void resetArrakisWind();
void chapterEnable(){resetArrakisWind();reconstructionFog(false);reconstructionFx=false;shiftFxMode=shiftFxEnabled=false;chapterLightLastReport=-100;for(auto &a:chapterLamps)a=ChapterLamp();chapterMode=true;labEnabled=true;labMaterialLighting=false;atriumLighting=false;resetAtriumFx();resetPermit();lastLabTelemetry=-1;labFrameCount=0;gEngfuncs.Con_Printf("HIVE_CHAPTER_ENABLED\n");}
pmtrace_t traceNativeTo(float *end){
    pmtrace_t trace={};
    auto *ev=gEngfuncs.pEventAPI;
    if(!ev){trace.startsolid=1;return trace;}
    ev->EV_SetUpPlayerPrediction(0,1);ev->EV_PushPMStates();
    ev->EV_SetSolidPlayers(-1);ev->EV_SetTraceHull(2);ev->EV_PlayerTrace(labEye,end,PM_STUDIO_IGNORE,-1,&trace);ev->EV_PopPMStates();
    return trace;
}
void labTrace(){
    if(!labEnabled||!gEngfuncs.pEventAPI)return;
    constexpr float rad=3.14159265358979323846f/180.0f;
    const float pitch=labAngles[0]*rad,yaw=labAngles[1]*rad;
    float end[3]={labEye[0]+96*std::cos(pitch)*std::cos(yaw),labEye[1]+96*std::cos(pitch)*std::sin(yaw),labEye[2]-96*std::sin(pitch)};
    const pmtrace_t trace=traceNativeTo(end);
    gEngfuncs.Con_Printf("HIVE_LAB_TRACE %.4f %d %d %.2f %.2f %.2f\n",trace.fraction,trace.ent,trace.startsolid,trace.endpos[0],trace.endpos[1],trace.endpos[2]);
}
void nativeTraceTarget(){
    // Query is local, read-only and limited to a short environmental interaction.
    if(!labEnabled||!gEngfuncs.pEventAPI||gEngfuncs.Cmd_Argc()!=5)return;
    const char *token=arg(1);const size_t len=std::strlen(token);
    if(!len||len>8)return;
    for(size_t i=0;i<len;i++)if(token[i]<'0'||token[i]>'9')return;
    float end[3]={};float dist2=0;
    for(int i=0;i<3;i++){if(!number(arg(i+2),end[i]))return;float d=end[i]-labEye[i];dist2+=d*d;}
    if(dist2>144*144){gEngfuncs.Con_Printf("HIVE_NATIVE_TRACE %s 0.0000 -1 1\n",token);return;}
    const pmtrace_t trace=traceNativeTo(end);
    gEngfuncs.Con_Printf("HIVE_NATIVE_TRACE %s %.4f %d %d\n",token,trace.fraction,trace.ent,trace.startsolid);
}
void labLight(){if(!labEnabled)return;labLightRight=!labLightRight;gEngfuncs.Con_Printf("HIVE_LAB_LIGHT %d\n",labLightRight?1:0);}
void drawLabLight(){
    if(!labEnabled||!labMaterialLighting||!gEngfuncs.pEfxAPI)return;
    dlight_t *dl=gEngfuncs.pEfxAPI->CL_AllocDlight(9230);
    if(!dl)return;
    dl->origin[0]=labLightRight?200.0f:-200.0f;
    dl->origin[1]=350.0f;dl->origin[2]=95.0f;
    dl->radius=380;dl->color.r=205;dl->color.g=210;dl->color.b=180;
    dl->die=gEngfuncs.GetClientTime()+.2f;dl->decay=0;dl->minlight=0;
}
void setAtriumFx(){
    if(!labEnabled||!atriumLighting||gEngfuncs.Cmd_Argc()!=2)return;
    float value;if(!number(arg(1),value)||(value!=0&&value!=1))return;
    atriumFxEnabled=value==1;
    if(!atriumFxEnabled)for(auto &p:puffs)p=AtriumPuff();
    gEngfuncs.Con_Printf("HIVE_ATRIUM_FX_MODE %d\n",atriumFxEnabled?1:0);
}
void toggleAtriumFx(){
    if(!labEnabled||!atriumLighting)return;
    atriumFxEnabled=!atriumFxEnabled;
    if(!atriumFxEnabled)for(auto &p:puffs)p=AtriumPuff();
    gEngfuncs.Con_Printf("HIVE_ATRIUM_FX_MODE %d\n",atriumFxEnabled?1:0);
}
void toggleAtriumParticles(){
    if(!labEnabled||!atriumLighting)return;
    atriumParticlesEnabled=!atriumParticlesEnabled;
    if(!atriumParticlesEnabled)for(auto &p:puffs)p=AtriumPuff();
    gEngfuncs.Con_Printf("HIVE_ATRIUM_PARTICLES_MODE %d\n",atriumParticlesEnabled?1:0);
}
void chapterLight(){
    if(!chapterMode||gEngfuncs.Cmd_Argc()!=9)return;
    float v[8];for(int i=0;i<8;i++)if(!number(arg(i+1),v[i]))return;
    const int slot=static_cast<int>(v[0]);if(slot<0||slot>=8||slot!=v[0]||v[7]<80||v[7]>450)return;
    for(int i=4;i<7;i++)if(v[i]<0||v[i]>255)return;
    auto &a=chapterLamps[slot];a.present=true;a.radius=v[7];for(int i=0;i<3;i++){a.origin[i]=v[i+1];a.rgb[i]=static_cast<unsigned char>(v[i+4]);}
}
void drawChapterLights(){
    if(!chapterMode||!gEngfuncs.pEfxAPI||(shiftFxMode&&!shiftFxEnabled))return;
    const float now=gEngfuncs.GetClientTime();const float* eye=renderEye();
    int activeLights=0;bool chosen[8]={};for(int n=0;n<4;n++){int closest=-1;float best=1000.f*1000.f;
      for(int i=0;i<8;i++){const auto &a=chapterLamps[i];if(chosen[i]||!a.present)continue;const float d=distanceSquared(a.origin,eye),range=a.radius+250;if(d<best&&d<range*range){best=d;closest=i;}}
      if(closest<0)break;chosen[closest]=true;const auto &a=chapterLamps[closest];
      auto *dl=gEngfuncs.pEfxAPI->CL_AllocDlight(9400+closest);if(!dl)continue;
      for(int i=0;i<3;i++)dl->origin[i]=a.origin[i];dl->radius=a.radius;dl->color.r=a.rgb[0];dl->color.g=a.rgb[1];dl->color.b=a.rgb[2];dl->die=now+.2f;dl->decay=0;dl->minlight=0;activeLights++;
    }
    if(now-chapterLightLastReport>=1.f){chapterLightLastReport=now;hiveTelemetry("HIVE_CHAPTER_LIGHTS %d\n",activeLights);}
}
void drawAtriumLights(){
    if(!labEnabled||!atriumLighting||!gEngfuncs.pEfxAPI)return;
    constexpr float positions[4][3]={{-594,-684,242},{-594,-144,242},{-594,324,242},{594,-324,242}};
    const float* eye=renderEye();const float now=gEngfuncs.GetClientTime();
    fxLightCount=0;
    for(int i=0;i<4;i++){
        if(distanceSquared(positions[i],eye)>740*740)continue;
        dlight_t *dl=gEngfuncs.pEfxAPI->CL_AllocDlight(9300+i);if(!dl)continue;
        for(int k=0;k<3;k++)dl->origin[k]=positions[i][k];
        dl->radius=235;dl->color.r=236;dl->color.g=165;dl->color.b=85;
        dl->die=now+.2f;dl->decay=0;dl->minlight=0;++fxLightCount;
    }
    if(!atriumFxEnabled)return;
    for(int i=0;i<4;i++){
        const auto &a=kAtriumAccents[i];const float range=a.radius+350;
        if(distanceSquared(a.origin,eye)>range*range||fxLightCount>=4)continue;
        dlight_t *dl=gEngfuncs.pEfxAPI->CL_AllocDlight(9310+i);if(!dl)continue;
        for(int k=0;k<3;k++)dl->origin[k]=a.origin[k];
        dl->radius=a.radius;
        dl->color.r=static_cast<unsigned char>(a.rgb[0]);dl->color.g=static_cast<unsigned char>(a.rgb[1]);dl->color.b=static_cast<unsigned char>(a.rgb[2]);
        dl->die=now+.2f;dl->decay=0;dl->minlight=0;++fxLightCount;
    }
}
void spawnAtriumPuff(int id,float now){
    for(auto &p:puffs){
        if(now<p.born+p.life)continue;
        const auto &v=kAtriumVents[id];p.born=now;p.life=2.65f;
        p.scale=gEngfuncs.pfnRandomFloat(.70f,.95f);
        for(int i=0;i<3;i++){p.origin[i]=v.origin[i]+gEngfuncs.pfnRandomFloat(-5,5);p.vel[i]=v.direction[i]*27+gEngfuncs.pfnRandomFloat(-3,3);}
        return; // bounded pool, never catch up missed emissions.
    }
}
void drawArrakisDust(){
    if(!chapterMode||!gEngfuncs.pEfxAPI)return;
    const float now=gEngfuncs.GetClientTime();int submitted=0;
    bool hasWorm=false;
    for(int i=16;i<32;i++)if(active.actors[i].present&&!std::strncmp(active.actors[i].model,"models/hive/arrakis_worm_",25)){hasWorm=true;break;}
    if(!hasWorm)return;
    if(!steamAttempted&&hasWorm){steamAttempted=true;steamModel=gEngfuncs.CL_LoadModel("sprites/hive/atrium_steam.spr",&steamIndex);if(!steamModel&&IEngineStudio.Mod_ForName)steamModel=IEngineStudio.Mod_ForName("sprites/hive/atrium_steam.spr",0);}
    if(!steamModel)return;
    // High-volume ground-hugging clouds and rising wakes stay in the far
    // field; native transparent entities expand and dissipate, never block.
    if(hasWorm&&now-fxLastDust>=.12f){fxLastDust=now;
      int spawned=0;
      for(int i=16;i<32&&spawned<5;i++){
        const auto &a=active.actors[i];if(!a.present||std::strncmp(a.model,"models/hive/arrakis_worm_",25)||a.position[2]>410)continue;
        for(auto &p:puffs){if(now<p.born+p.life)continue;p.born=now;p.life=gEngfuncs.pfnRandomFloat(3.0f,4.7f);p.scale=gEngfuncs.pfnRandomFloat(5.5f,9.2f);
          p.origin[0]=a.position[0]+gEngfuncs.pfnRandomFloat(-120,120);p.origin[1]=a.position[1]+gEngfuncs.pfnRandomFloat(-95,95);p.origin[2]=std::max(110.f,a.position[2]-105.f);
          p.vel[0]=gEngfuncs.pfnRandomFloat(-42,58);p.vel[1]=gEngfuncs.pfnRandomFloat(-35,20);p.vel[2]=gEngfuncs.pfnRandomFloat(24,68);spawned++;break;}
      }
    }
    for(int i=0;i<kMaxAtriumPuffs;i++){const auto &p=puffs[i];const float age=now-p.born;if(age<0||age>=p.life)continue;const float u=age/p.life;
      auto &e=puffEntities[i];e=cl_entity_t{};e.model=steamModel;e.index=1200+i;e.curstate.modelindex=steamIndex;e.curstate.rendermode=kRenderTransTexture;
      e.curstate.renderamt=static_cast<int>(245*std::min(1.f,u*9.f)*(1-u)*(1-u*.45f));e.curstate.rendercolor.r=218;e.curstate.rendercolor.g=166;e.curstate.rendercolor.b=111;e.curstate.scale=p.scale+6.8f*u;e.curstate.frame=0;e.curstate.framerate=0;
      for(int k=0;k<3;k++){e.origin[k]=p.origin[k]+p.vel[k]*age;e.curstate.origin[k]=e.origin[k];}if(gEngfuncs.CL_CreateVisibleEntity(ET_NORMAL,&e))submitted++;
    }
    if(submitted&&now-fxLastReport>1.f){fxLastReport=now;hiveTelemetry("HIVE_ARRAKIS_DUST %d\n",submitted);}
}
// R10 V2: original bounded alpha-textured native Arrakis ambient dust.
// Independent of worm puffs, Shift/Tithe effects, global RNG and world state.
// Native sprites retain scene depth and true world-space movement; no HUD.
constexpr int kArrakisWindPuffs=18;
struct ArrakisWindPuff {float born=-100,life=0,scale=0,origin[3]={},vel[3]={};int frame=0;};
struct ArrakisWindField {float origin[3],interval;};
constexpr ArrakisWindField kArrakisWindFields[]={
 {{-58.f,-1008.f,24.f},.68f},
 {{100.8f,-648.f,24.f},.79f},
 {{-838.8f,-620.f,24.f},.79f},
 {{486.f,72.f,24.f},.89f}
};
ArrakisWindPuff arrakisWindPuffs[kArrakisWindPuffs];
cl_entity_t arrakisWindEntities[kArrakisWindPuffs];
model_t *arrakisWindModel=nullptr;int arrakisWindIndex=0;
bool arrakisWindEnabled=false,arrakisWindAttempted=false;
float arrakisWindEmit[4]={-100,-100,-100,-100},arrakisWindClock=-100,arrakisWindReport=-100;
unsigned arrakisWindSequence=0;
bool arrakisWindMap(){
    if(!gEngfuncs.pfnGetLevelName)return false;
    const char *map=gEngfuncs.pfnGetLevelName();
    return map&&(!std::strcmp(map,"maps/arrakis_basin.bsp")||!std::strcmp(map,"arrakis_basin"));
}
void clearArrakisWindPuffs(){
    for(auto &p:arrakisWindPuffs)p=ArrakisWindPuff();
    for(float &t:arrakisWindEmit)t=-100;
    arrakisWindClock=arrakisWindReport=-100;arrakisWindSequence=0;
}
void resetArrakisWind(){
    clearArrakisWindPuffs();arrakisWindEnabled=arrakisWindAttempted=false;
    arrakisWindModel=nullptr;arrakisWindIndex=0;
}
void arrakisWindControl(){
    if(!chapterMode||!arrakisWindMap()||gEngfuncs.Cmd_Argc()!=2)return;
    float x;if(!number(arg(1),x)||(x!=0&&x!=1))return;
    const bool request=x!=0;if(request==arrakisWindEnabled)return;
    arrakisWindEnabled=request;clearArrakisWindPuffs();
    hiveTelemetry("HIVE_ARRAKIS_WIND_MODE %d\n",request?1:0);
    if(!request)hiveTelemetry("HIVE_ARRAKIS_WIND %d %d %d\n",0,0,0);
}
float arrakisWindRandom(unsigned v){
    // Local deterministic visual-only integer hash, no engine RNG.
    v^=v>>16;v*=0x7feb352du;v^=v>>15;v*=0x846ca68bu;v^=v>>16;
    return (v&0xffffu)/65535.f;
}
void drawArrakisWind(){
    if(!chapterMode||!nativeActors||enabled||!arrakisWindEnabled||!arrakisWindMap())return;
    const float now=gEngfuncs.GetClientTime();const float *eye=renderEye();
    if(now<arrakisWindClock)clearArrakisWindPuffs();
    arrakisWindClock=now;
    if(!arrakisWindAttempted){
        arrakisWindAttempted=true;
        const char *path="sprites/hive/arrakis_wind.spr";
        arrakisWindModel=gEngfuncs.CL_LoadModel(path,&arrakisWindIndex);
        if(!arrakisWindModel&&IEngineStudio.Mod_ForName)arrakisWindModel=IEngineStudio.Mod_ForName(path,0);
        hiveTelemetry("HIVE_ARRAKIS_WIND_MODEL %d\n",arrakisWindModel?1:0);
    }
    if(!arrakisWindModel)return;
    const float along[2]={.91354546f,.40673664f},cross[2]={-.40673664f,.91354546f};
    int near=0,submitted=0;
    for(int i=0;i<4;i++){
        const auto &f=kArrakisWindFields[i];
        if(distanceSquared(f.origin,eye)>850.f*850.f)continue;
        ++near;if(now<arrakisWindEmit[i])continue;
        // Never catch up missed emissions, one new puff per field per frame.
        for(auto &p:arrakisWindPuffs){
            if(now<p.born+p.life)continue;
            const unsigned id=++arrakisWindSequence*31u+unsigned(i)*17u;
            const float drift=40.f+13.f*arrakisWindRandom(id+3),lateral=-4.f+8.f*arrakisWindRandom(id+4);
            const float upstream=-64.f+24.f*arrakisWindRandom(id+1),side=-26.f+52.f*arrakisWindRandom(id+2);
            p.born=now;p.life=2.7f+.6f*arrakisWindRandom(id+5);p.scale=.78f+.22f*arrakisWindRandom(id+6);
            p.frame=int(id%3u);
            for(int j=0;j<2;j++){p.origin[j]=f.origin[j]+along[j]*upstream+cross[j]*side;p.vel[j]=along[j]*drift+cross[j]*lateral;}
            p.origin[2]=22.f+4.f*arrakisWindRandom(id+7);p.vel[2]=1.60f+.60f*arrakisWindRandom(id+8);
            arrakisWindEmit[i]=now+f.interval+.13f*arrakisWindRandom(id+9);break;
        }
    }
    for(int i=0;i<kArrakisWindPuffs;i++){
        const auto &p=arrakisWindPuffs[i];const float age=now-p.born;
        if(age<0||age>=p.life)continue;
        const float u=age/p.life;
        auto &e=arrakisWindEntities[i];e=cl_entity_t{};e.model=arrakisWindModel;e.index=1550+i;
        e.curstate.modelindex=arrakisWindIndex;e.curstate.rendermode=kRenderTransAlpha;
        const float fade=std::min(1.f,u*5.f)*(1.f-u)*(1.f-u*.35f);
        e.curstate.renderamt=int(190.f*fade);e.curstate.rendercolor.r=255;e.curstate.rendercolor.g=255;e.curstate.rendercolor.b=255;
        e.curstate.scale=p.scale+.12f*u;e.curstate.frame=float(p.frame);e.curstate.framerate=0;
        for(int j=0;j<3;j++){e.origin[j]=p.origin[j]+p.vel[j]*age;e.curstate.origin[j]=e.origin[j];}
        // Ordinary native transparent sprites; real geometry depth, no dynamic
        // lighting modification, no overlay, no server command or collision.
        if(e.curstate.renderamt>0&&gEngfuncs.CL_CreateVisibleEntity(ET_NORMAL,&e))++submitted;
    }
    if(now-arrakisWindReport>=.7f){arrakisWindReport=now;hiveTelemetry("HIVE_ARRAKIS_WIND %d %d %u\n",submitted,near,arrakisWindSequence);}
}

// Bounded native client-rendered atmosphere for Shift VII art pass only.
// Original sprite is mounted locally; no simulated server objects or sounds.
constexpr int kShiftPuffs=18;
struct ShiftPuff{float born=-100,life=0,scale=0,origin[3]={},velocity[3]={};bool dust=false;};
ShiftPuff shiftPuffs[kShiftPuffs];cl_entity_t shiftPuffEntities[kShiftPuffs];
float shiftEmitAt[5]={-100,-100,-100,-100,-100},shiftFxClock=-100,shiftFxReport=-100;
void shiftFxControl(){if(!chapterMode||gEngfuncs.Cmd_Argc()!=2)return;float x;if(!number(arg(1),x)||(x!=0&&x!=1))return;shiftFxMode=true;shiftFxEnabled=x!=0;if(!shiftFxEnabled)for(auto &p:shiftPuffs)p=ShiftPuff();hiveTelemetry("HIVE_SHIFT_FX_MODE %d\n",shiftFxEnabled?1:0);}
void drawShiftFx(){
    if(!chapterMode||!shiftFxMode||!shiftFxEnabled||!gEngfuncs.pEfxAPI)return;
    const float now=gEngfuncs.GetClientTime();const float* eye=renderEye();
    if(now<shiftFxClock){for(auto &p:shiftPuffs)p=ShiftPuff();for(float &t:shiftEmitAt)t=-100;shiftFxReport=-100;}
    shiftFxClock=now;
    if(!steamAttempted){steamAttempted=true;steamModel=gEngfuncs.CL_LoadModel("sprites/hive/atrium_steam.spr",&steamIndex);if(!steamModel&&IEngineStudio.Mod_ForName)steamModel=IEngineStudio.Mod_ForName("sprites/hive/atrium_steam.spr",0);}
    if(!steamModel)return;
    // Service vent, upper archive duct, ration wall vent, and tiny plaza dust.
    constexpr float emitters[5][3]={{599,126,42},{-603,-36,132},{-604,684,45},{0,-375,158},{186,-351,16}};
    int active=0,submitted=0;
    for(int i=0;i<5;i++){
      if(distanceSquared(emitters[i],eye)>650*650)continue;active++;
      if(now-shiftEmitAt[i]<(i==3?.42f:.65f))continue;shiftEmitAt[i]=now;
      for(auto &p:shiftPuffs){if(now<p.born+p.life)continue;p.born=now;p.dust=i==3;p.life=p.dust?3.6f:(i==4?4.f:3.2f);p.scale=p.dust?.045f:(i==4?1.35f:.75f);
       for(int k=0;k<3;k++){p.origin[k]=emitters[i][k]+gEngfuncs.pfnRandomFloat(p.dust?-70.f:-5.f,p.dust?70.f:5.f);p.velocity[k]=gEngfuncs.pfnRandomFloat(-5,5);}
       p.velocity[2]+=p.dust?-2.f:(i==4?8.f:22.f);if(i==4)p.velocity[0]-=12.f;break;}
    }
    for(int i=0;i<kShiftPuffs;i++){const auto &p=shiftPuffs[i];float age=now-p.born;if(age<0||age>=p.life)continue;float u=age/p.life;auto &e=shiftPuffEntities[i];e=cl_entity_t{};e.model=steamModel;e.index=1450+i;e.curstate.modelindex=steamIndex;e.curstate.rendermode=kRenderTransTexture;e.curstate.renderamt=static_cast<int>((p.dust?95.f:155.f)*std::min(1.f,u*7.f)*(1-u)*(1-u));e.curstate.rendercolor.r=174;e.curstate.rendercolor.g=192;e.curstate.rendercolor.b=183;e.curstate.scale=p.scale+(p.dust?.025f:1.65f)*u;e.curstate.frame=0;e.curstate.framerate=0;
      for(int k=0;k<3;k++){e.origin[k]=p.origin[k]+p.velocity[k]*age;e.curstate.origin[k]=e.origin[k];}if(gEngfuncs.CL_CreateVisibleEntity(ET_NORMAL,&e))submitted++;
    }
    if(now-shiftFxReport>=1.f){shiftFxReport=now;hiveTelemetry("HIVE_SHIFT_FX %d %d\n",submitted,active);}
}
void drawAtriumFx(){
    if(!labEnabled||!atriumLighting||!gEngfuncs.pEfxAPI)return;
    const float now=gEngfuncs.GetClientTime();const float* eye=renderEye();
    if(now<fxClock){for(auto &p:puffs)p=AtriumPuff();for(float &t:fxLastEmit)t=-100;fxLastDust=fxLastReport=-100;}
    fxClock=now;int submitted=0,nearVents=0;
    if(atriumFxEnabled&&atriumParticlesEnabled){
        if(!steamAttempted){
            steamAttempted=true;
            const char *path="sprites/hive/atrium_steam.spr";
            steamModel=gEngfuncs.CL_LoadModel(path,&steamIndex);
            if(!steamModel&&IEngineStudio.Mod_ForName)steamModel=IEngineStudio.Mod_ForName(path,0);
            gEngfuncs.Con_Printf("HIVE_ATRIUM_STEAM_MODEL %d\n",steamModel?1:0);
        }
        for(int i=0;i<3;i++){
            if(distanceSquared(kAtriumVents[i].origin,eye)>720*720)continue;
            ++nearVents;
            if(steamModel&&now-fxLastEmit[i]>=.48f){fxLastEmit[i]=now;spawnAtriumPuff(i,now);}
        }
        for(int i=0;i<kMaxAtriumPuffs;i++){
            const auto &p=puffs[i];const float age=now-p.born;if(!steamModel||age<0||age>=p.life)continue;
            const float u=age/p.life;
            cl_entity_t &e=puffEntities[i];e=cl_entity_t{};
            e.model=steamModel;e.index=1200+i;e.curstate.modelindex=steamIndex;
            e.curstate.rendermode=kRenderTransTexture;
            e.curstate.renderamt=static_cast<int>(220*std::min(1.0f,u*7.0f)*(1-u)*(1-u));
            e.curstate.rendercolor.r=185;e.curstate.rendercolor.g=194;e.curstate.rendercolor.b=191;
            e.curstate.scale=p.scale+u*1.65f;e.curstate.framerate=0;e.curstate.frame=0;
            for(int j=0;j<3;j++){e.origin[j]=p.origin[j]+p.vel[j]*age;e.curstate.origin[j]=e.origin[j];}
            if(distanceSquared(e.origin,eye)>790*790||e.curstate.renderamt<2)continue;
            if(gEngfuncs.CL_CreateVisibleEntity(ET_NORMAL,&e))++submitted;
        }
        if(now-fxLastDust>=.28f){
            fxLastDust=now;
            for(const auto &origin:kAtriumDust){
                if(distanceSquared(origin,eye)>375*375)continue;
                particle_t *p=gEngfuncs.pEfxAPI->R_AllocParticle(steamParticle);if(!p)continue;
                p->type=pt_clientcustom;p->die=now+1.6f;
                for(int k=0;k<3;k++){p->org[k]=origin[k]+gEngfuncs.pfnRandomFloat(-28,28);p->vel[k]=gEngfuncs.pfnRandomFloat(-8,8);}
                p->color=gEngfuncs.pEfxAPI->R_LookupColor(137,151,145);gEngfuncs.pEfxAPI->R_GetPackedColor(&p->packedColor,p->color);++fxDustCount;
            }
        }
    }
    if(now-fxLastReport>=2.0f){
        fxLastReport=now;
        gEngfuncs.Con_Printf("HIVE_ATRIUM_FX %d %d %d %d %d %.1f %.1f %.1f %d\n",atriumFxEnabled?1:0,submitted,fxDustCount,fxLightCount,nearVents,eye[0],eye[1],eye[2],atriumParticlesEnabled?1:0);
        fxDustCount=0;
    }
}
void inspectArrivalPermit(){
    if(!labEnabled||!atriumLighting||gEngfuncs.Cmd_Argc()!=2)return;
    float value;if(!number(arg(1),value)||(value!=0&&value!=1))return;
    if(value==0){if(permitUntil>0)gEngfuncs.Con_Printf("HIVE_ARRIVAL_PERMIT_RENDER 0\n");permitUntil=0;permitRendered=false;return;}
    if(!nativeActors||enabled)return;
    permitStart=gEngfuncs.GetClientTime();permitUntil=permitStart+3.4f;permitRendered=false;
}
void drawArrivalPermit(){
    if(!nativeActors||enabled||!labEnabled||!atriumLighting||permitUntil<=0)return;
    const float now=gEngfuncs.GetClientTime();
    if(now<permitStart||now>=permitUntil){permitUntil=0;permitRendered=false;gEngfuncs.Con_Printf("HIVE_ARRIVAL_PERMIT_RENDER 0\n");return;}
    if(!permitAttempted){
        permitAttempted=true;const char *path="models/hive/atrium_permit.mdl";
        permitModel=gEngfuncs.CL_LoadModel(path,&permitIndex);
        if(!permitModel&&IEngineStudio.Mod_ForName)permitModel=IEngineStudio.Mod_ForName(path,0);
        gEngfuncs.Con_Printf("HIVE_ARRIVAL_PERMIT_MODEL %d\n",permitModel?1:0);
    }
    if(!permitModel)return;
    const float intro=std::min(1.0f,(now-permitStart)/.32f),outro=std::min(1.0f,(permitUntil-now)/.35f);
    const float down=-14.0f*(1.0f-std::min(intro,outro));
    float forward[3],right[3],up[3];gEngfuncs.pfnAngleVectors(labAngles,forward,right,up);
    cl_entity_t &e=permitEntity;e=cl_entity_t{};e.model=permitModel;e.index=1300;e.curstate.modelindex=permitIndex;
    e.curstate.rendermode=kRenderNormal;e.curstate.renderamt=255;e.curstate.scale=1;e.curstate.framerate=1;
    for(int k=0;k<3;k++){
        e.origin[k]=labEye[k]+forward[k]*5.0f+up[k]*down;
        e.curstate.origin[k]=e.origin[k];e.angles[k]=labAngles[k];e.curstate.angles[k]=e.angles[k];
    }
    if(gEngfuncs.CL_CreateVisibleEntity(ET_NORMAL,&e)&&!permitRendered&&intro>=.85f){permitRendered=true;gEngfuncs.Con_Printf("HIVE_ARRIVAL_PERMIT_RENDER 1\n");}
}
void clear(){resetArrakisWind();reconstructionFog(false);reconstructionFx=false;chapterMode=false;npcProbe=false;shiftFxMode=shiftFxEnabled=false;resetAtriumFx();resetPermit();arrivalLookMode=arrivalLookEnabled=false;arrivalLookAfter=0;nativeActors=false;enabled=collecting=false;atmosphere=false;labEnabled=false;atriumLighting=false;active=Frame();}
} // namespace

// R21: original source-supported scattering, same native depth-tested
// transparent triangle phase. Bounded five real fixture cones; this is
// an artistic approximation, not a volumetric raymarch.
static float r21Smooth(float a,float b,float x){float t=std::max(0.f,std::min(1.f,(x-a)/(b-a)));return t*t*(3.f-2.f*t);}
static float r21Dot(const float*a,const float*b){return a[0]*b[0]+a[1]*b[1]+a[2]*b[2];}
static bool drawAuthorityScattering(const float *eye,int &primary,int &upper,int &planes){
    if(!reconstructionFx||!gEngfuncs.pTriAPI)return false;
    if(!authorityScatterAttempted){authorityScatterAttempted=true;authorityScatterModel=gEngfuncs.CL_LoadModel("sprites/hive/authority_scatter.spr",&authorityScatterIndex);if(!authorityScatterModel&&IEngineStudio.Mod_ForName)authorityScatterModel=IEngineStudio.Mod_ForName("sprites/hive/authority_scatter.spr",0);}
    auto *tri=gEngfuncs.pTriAPI;if(!authorityScatterModel||!tri->SpriteTexture(authorityScatterModel,0))return false;
    tri->RenderMode(kRenderTransAdd);tri->CullFace(TRI_NONE);
    for(int si=0;si<kAuthorityShaftCount;si++){
      const auto &s=kAuthorityShafts[si];float mid[3],toEye[3],seg[3],nearVec[3];
      for(int j=0;j<3;j++){mid[j]=(s.top[j]+s.bottom[j])*.5f;toEye[j]=eye[j]-mid[j];seg[j]=s.bottom[j]-s.top[j];nearVec[j]=eye[j]-s.top[j];}
      float dist=std::sqrt(r21Dot(toEye,toEye));if(dist>=1120.f||dist<.01f)continue;
      float t=std::max(0.f,std::min(1.f,r21Dot(nearVec,seg)/std::max(1.f,r21Dot(seg,seg))));for(int j=0;j<3;j++){nearVec[j]-=t*seg[j];toEye[j]/=dist;}
      const float nearDist=std::sqrt(r21Dot(nearVec,nearVec));
      // Keep faint local scatter within the column, never a bright near veil.
      const float distanceGain=.45f+.55f/(1.f+(dist/400.f)*(dist/400.f));
      const float fade=(.18f+.82f*r21Smooth(22.f,94.f,nearDist))*(1.f-r21Smooth(850.f,1120.f,dist))*distanceGain;if(fade<.015f)continue;
      float dirs[4][3],weights[4],sum=0;
      for(int a=0;a<4;a++){
        const float phi=a*.7853981634f;for(int j=0;j<3;j++)dirs[a][j]=std::cos(phi)*s.u[j]+std::sin(phi)*s.v[j];
        const float n[3]={s.axis[1]*dirs[a][2]-s.axis[2]*dirs[a][1],s.axis[2]*dirs[a][0]-s.axis[0]*dirs[a][2],s.axis[0]*dirs[a][1]-s.axis[1]*dirs[a][0]};
        const float nd=r21Dot(n,toEye);weights[a]=nd<0.f?-nd:nd;sum+=weights[a];
      }
      if(sum<.04f)continue;const float angular=r21Smooth(.12f,.65f,sum);
      int drawn=0;
      for(int a=0;a<4;a++){
        const float alpha=s.opacity*fade*angular*weights[a]/sum;if(alpha<.004f)continue;
        float A[3],B[3],C[3],D[3];for(int j=0;j<3;j++){A[j]=s.top[j]-s.topRadius*dirs[a][j];B[j]=s.top[j]+s.topRadius*dirs[a][j];C[j]=s.bottom[j]+s.bottomRadius*dirs[a][j];D[j]=s.bottom[j]-s.bottomRadius*dirs[a][j];}
        tri->Begin(TRI_QUADS);tri->Color4f(s.color[0],s.color[1],s.color[2],alpha);
        tri->TexCoord2f(0,0);tri->Vertex3fv(A);tri->TexCoord2f(1,0);tri->Vertex3fv(B);tri->TexCoord2f(1,1);tri->Vertex3fv(C);tri->TexCoord2f(0,1);tri->Vertex3fv(D);tri->End();++drawn;
      }
      if(drawn){planes+=drawn;if(si<kAuthorityPrimaryCount)++primary;else ++upper;}
    }
    tri->CullFace(TRI_FRONT);tri->RenderMode(kRenderNormal);
    return true;
}

// R21 V4: low density source-local broad scattering around the existing
// cold plaza practical. Same depth-tested native transparent phase and
// original steam texture, bounded to one exact source cone, never a screen filter.
static int drawAuthorityPlazaDiffuse(const float *eye,float &density){
    auto *tri=gEngfuncs.pTriAPI;const auto &s=kAuthorityPlazaScatter;
    float mid[3],toEye[3],seg[3],nearVec[3];for(int j=0;j<3;j++){mid[j]=(s.top[j]+s.bottom[j])*.5f;toEye[j]=eye[j]-mid[j];seg[j]=s.bottom[j]-s.top[j];nearVec[j]=eye[j]-s.top[j];}
    const float dist=std::sqrt(r21Dot(toEye,toEye));if(dist<=.01f)return 0;
    const float t=std::max(0.f,std::min(1.f,r21Dot(nearVec,seg)/std::max(1.f,r21Dot(seg,seg))));for(int j=0;j<3;j++){nearVec[j]-=t*seg[j];toEye[j]/=dist;}
    const float nearDist=std::sqrt(r21Dot(nearVec,nearVec));
    density=(1.f-r21Smooth(100.f,310.f,nearDist))*(.78f+.22f*r21Smooth(20.f,90.f,nearDist))*(.5f+.5f/(1.f+(dist/450.f)*(dist/450.f)));
    if(density<.015f)return 0;
    float dirs[3][3],weights[3],sum=0;
    for(int a=0;a<3;a++){const float phi=a*1.04719755f;for(int j=0;j<3;j++)dirs[a][j]=std::cos(phi)*s.u[j]+std::sin(phi)*s.v[j];const float n[3]={s.axis[1]*dirs[a][2]-s.axis[2]*dirs[a][1],s.axis[2]*dirs[a][0]-s.axis[0]*dirs[a][2],s.axis[0]*dirs[a][1]-s.axis[1]*dirs[a][0]};const float nd=r21Dot(n,toEye);weights[a]=nd<0.f?-nd:nd;sum+=weights[a];}
    if(sum<.04f)return 0;int drawn=0;
    for(int a=0;a<3;a++){const float topAlpha=.30f*density*weights[a]/sum,bottomAlpha=.18f*density*weights[a]/sum;if(topAlpha<.004f)continue;float A[3],B[3],C[3],D[3];for(int j=0;j<3;j++){A[j]=s.top[j]-s.topRadius*dirs[a][j];B[j]=s.top[j]+s.topRadius*dirs[a][j];C[j]=s.bottom[j]+s.bottomRadius*dirs[a][j];D[j]=s.bottom[j]-s.bottomRadius*dirs[a][j];}
      tri->Begin(TRI_QUADS);tri->Color4f(s.color[0],s.color[1],s.color[2],topAlpha);tri->TexCoord2f(0,0);tri->Vertex3fv(A);tri->TexCoord2f(1,0);tri->Vertex3fv(B);tri->Color4f(s.color[0],s.color[1],s.color[2],bottomAlpha);tri->TexCoord2f(1,1);tri->Vertex3fv(C);tri->TexCoord2f(0,1);tri->Vertex3fv(D);tri->End();++drawn;
    }return drawn;
}

// Depth-tested world-space light shafts, not screen overlays or a claim
// of physically accurate volumetric scattering. Two crossed textured
// surfaces per fixture, bounded by authored lamp/floor coordinates.
void Hive_DrawShiftAtmosphere(){
    if(!chapterMode||!shiftFxMode||!shiftFxEnabled||!steamModel||!gEngfuncs.pTriAPI)return;
    auto *tri=gEngfuncs.pTriAPI;if(!tri->SpriteTexture(steamModel,0))return;
    struct Shaft{float top[3],bottom[3],wide;float r,g,b;};
    static const Shaft shafts[]={
      {{0,-424.8f,237.6f},{0,-432.f,15.f},68.f,.55f,.83f,.91f},
      {{0,-748.8f,237.6f},{0,-720.f,15.f},67.f,.54f,.75f,.88f},
      {{0,-115.2f,237.6f},{0,-72.f,18.f},58.f,.95f,.70f,.36f},
      {{504,108,183.6f},{504,140.4f,18.f},52.f,.38f,.83f,.72f}
    };
    static const Shaft reconstructed[]={
      {{0,-687.6f,186.8f},{0,-687.6f,14.f},78.f,.95f,.66f,.30f},
      {{0,-424.8f,176.4f},{0,-428.4f,14.f},74.f,.49f,.78f,.94f},
      {{0,-115.2f,199.4f},{0,-75.6f,18.f},70.f,1.f,.74f,.32f},
      {{504,108,183.6f},{504,140.4f,18.f},52.f,.38f,.83f,.72f}
    };
    const float *eye=renderEye();int submitted=0,upper=0,scatteringPlanes=0;
    const bool revised=drawAuthorityScattering(eye,submitted,upper,scatteringPlanes);
    // Always restore old steam texture and retain the fourth service shaft exact.
    if(!tri->SpriteTexture(steamModel,0))return;
    tri->RenderMode(kRenderTransAdd);tri->CullFace(TRI_NONE);
    float plazaDensity=0.f;const int plazaPlanes=revised?drawAuthorityPlazaDiffuse(eye,plazaDensity):0;
    const Shaft* current=reconstructionFx?reconstructed:shafts;
    for(int si=revised?3:0;si<4;si++){const auto &s=current[si];
      if(distanceSquared(s.bottom,eye)>740.f*740.f)continue;
      for(int axis=0;axis<(reconstructionFx?3:2);axis++){
        float a[3]={s.top[0],s.top[1],s.top[2]},b[3]={s.top[0],s.top[1],s.top[2]},c[3]={s.bottom[0],s.bottom[1],s.bottom[2]},d[3]={c[0],c[1],c[2]};
        if(reconstructionFx){
          const float phi=axis*1.04719755f,dx=std::cos(phi),dy=std::sin(phi);
          a[0]-=9.f*dx;a[1]-=9.f*dy;b[0]+=9.f*dx;b[1]+=9.f*dy;
          c[0]+=s.wide*dx;c[1]+=s.wide*dy;d[0]-=s.wide*dx;d[1]-=s.wide*dy;
        }else{a[axis]-=9.f;b[axis]+=9.f;c[axis]+=s.wide;d[axis]-=s.wide;}
        tri->Begin(TRI_QUADS);
        tri->Color4f(s.r,s.g,s.b,reconstructionFx?.35f:.22f);tri->TexCoord2f(0,0);tri->Vertex3fv(a);tri->TexCoord2f(1,0);tri->Vertex3fv(b);
        tri->Color4f(s.r,s.g,s.b,reconstructionFx?.045f:.025f);tri->TexCoord2f(1,1);tri->Vertex3fv(c);tri->TexCoord2f(0,1);tri->Vertex3fv(d);tri->End();
      }
      submitted++;
    }
    tri->CullFace(TRI_FRONT);tri->RenderMode(kRenderNormal);
    static float report=-100.f;const float now=gEngfuncs.GetClientTime();
    if(now-report>=1.f||now<report){report=now;hiveTelemetry("HIVE_SHIFT_SHAFTS %d\n",submitted);hiveTelemetry("HIVE_R21_SHAFTS %d %d %d %d\n",revised?1:0,submitted,upper,scatteringPlanes);hiveTelemetry("HIVE_R21_PLAZA %d %.3f\n",plazaPlanes,plazaDensity);}
}

void Hive_Init(){
    gEngfuncs.pfnAddCommand("hive_ping",ping);
    gEngfuncs.pfnAddCommand("hive_begin",begin);
    gEngfuncs.pfnAddCommand("hive_actor",actor);
    gEngfuncs.pfnAddCommand("hive_static",staticActor);
    gEngfuncs.pfnAddCommand("hive_worm_pose",wormActor);
    gEngfuncs.pfnAddCommand("hive_camera",camera);
    gEngfuncs.pfnAddCommand("hive_commit",commit);
    gEngfuncs.pfnAddCommand("hive_native_commit",nativeCommit);
    gEngfuncs.pfnAddCommand("hive_camera_mode",cameraMode);
    gEngfuncs.pfnAddCommand("hive_arrival_gate",arrivalGate);
    gEngfuncs.pfnAddCommand("hive_shift_gate",shiftGate);
    gEngfuncs.pfnAddCommand("hive_npc_probe",npcProbeMode);
    gEngfuncs.pfnAddCommand("hive_shift_fx",shiftFxControl);
    gEngfuncs.pfnAddCommand("hive_arrakis_wind",arrakisWindControl);
    gEngfuncs.pfnAddCommand("hive_reconstruction_fx",reconstructionFxControl);
    gEngfuncs.pfnAddCommand("hive_arrival_permit",inspectArrivalPermit);
    gEngfuncs.pfnAddCommand("hive_arrival_look",arrivalLook);
    gEngfuncs.pfnAddCommand("hive_arrival_lift_start",arrivalLiftStart);
    gEngfuncs.pfnAddCommand("hive_arrival_lift_sample",arrivalLiftSample);
    gEngfuncs.pfnAddCommand("hive_arrival_camera",arrivalCameraUpdate);
    gEngfuncs.pfnAddCommand("hive_clear",clear);
    gEngfuncs.pfnAddCommand("hive_atmosphere",setAtmosphere);
    gEngfuncs.pfnAddCommand("hive_atrium_fx",setAtriumFx);
    gEngfuncs.pfnAddCommand("hive_atrium_fx_toggle",toggleAtriumFx);
    gEngfuncs.pfnAddCommand("hive_atrium_particles_toggle",toggleAtriumParticles);
    gEngfuncs.pfnAddCommand("hive_lab_enable",labEnable);
    gEngfuncs.pfnAddCommand("hive_space_enable",spaceEnable);
    gEngfuncs.pfnAddCommand("hive_chapter_enable",chapterEnable);
    gEngfuncs.pfnAddCommand("hive_chapter_light",chapterLight);
    gEngfuncs.pfnAddCommand("hive_lab_light",labLight);
    gEngfuncs.pfnAddCommand("hive_lab_trace",labTrace);
    gEngfuncs.pfnAddCommand("hive_native_trace",nativeTraceTarget);
}
bool Hive_Active(){return enabled;}
bool Hive_ArrivalLookAllowed(){return !arrivalLookMode||(arrivalLookEnabled&&gEngfuncs.GetClientTime()>=arrivalLookAfter);}
void Hive_ApplyCamera(ref_params_s *params){
    if(!enabled)return;
    // View originates from the confirmed MMO position, not the local HL spawn.
    for(int i=0;i<3;i++){params->vieworg[i]=active.origin[i];params->viewangles[i]=active.angles[i];}
}
void Hive_ApplyThirdPerson(ref_params_s *params){
    if(!labEnabled||enabled||!storyThirdPerson||!params){cameraDistance=0;return;}
    constexpr float rad=3.14159265358979323846f/180.f;
    const float yaw=params->cl_viewangles[1]*rad,pitch=params->cl_viewangles[0]*rad;
    const float start[3]={params->vieworg[0],params->vieworg[1],params->vieworg[2]};
    float end[3]={start[0]-88.f*std::cos(pitch)*std::cos(yaw),start[1]-88.f*std::cos(pitch)*std::sin(yaw),start[2]+88.f*std::sin(pitch)+12.f};
    // Point trace against native world collision, with a small clearance from walls.
    float origin[3]={start[0],start[1],start[2]};
    const auto *hit=gEngfuncs.PM_TraceLine(origin,end,PM_TRACELINE_PHYSENTSONLY,2,-1);
    const float d=std::sqrt(distanceSquared(origin,end));
    float fraction=1.f;if(hit)fraction=hit->startsolid||hit->allsolid?0.f:std::max(0.f,std::min(1.f,hit->fraction-(hit->fraction<1.f?6.f/std::max(1.f,d):0.f)));
    for(int k=0;k<3;k++)params->vieworg[k]=origin[k]+(end[k]-origin[k])*fraction;
    cameraDistance=d*fraction;
    // Look along the original view direction and slightly down toward the
    // player; traces remain from the native eye rather than the render origin.
    params->viewangles[0]+=std::atan2(12.f,88.f)/rad;
    const float now=gEngfuncs.GetClientTime();
    if(now-cameraReportTime>.3f||now<cameraReportTime){cameraReportTime=now;hiveTelemetry("HIVE_CAMERA_NATIVE %.2f %.2f\n",d,cameraDistance);}
}
void Hive_LabTelemetry(ref_params_s *params){
    if(!labEnabled||!params)return;
    reconstructionFog(chapterMode&&shiftFxMode&&shiftFxEnabled&&reconstructionFx);
    for(int i=0;i<3;i++){labEye[i]=params->simorg[i]+params->viewheight[i];labAngles[i]=params->cl_viewangles[i];}
    for(int i=0;i<3;i++)localActorPos[i]=params->simorg[i];
    const bool duck=shiftFxMode&&params->viewheight[2]<=14.f,ground=params->onground==1;
    localActorPos[2]-=duck?18.f:36.f;
    localActorSpeed=std::hypot(params->simvel[0],params->simvel[1]);localActorYaw=localActorSpeed>5.f?std::atan2(params->simvel[1],params->simvel[0])*180.f/3.14159265358979323846f:params->cl_viewangles[1];
    const float now=gEngfuncs.GetClientTime();
    if(ground&&!localActorGround)localActorLandAt=now;
    localActorGround=ground;
    int sequence=localActorSpeed>5.f?1:0;
    if(shiftFxMode){
        if(!ground)sequence=params->simvel[2]>0.f?(localActorSpeed>80.f?7:6):8;
        else if(duck)sequence=localActorSpeed>5.f?4:5;
        else if(now-localActorLandAt<.16f)sequence=9;
        else if(localActorSpeed>165.f)sequence=2;
    }
    if(sequence!=localActorSequence){localActorSequence=sequence;localActorPhase=0;if(shiftFxMode&&storyThirdPerson)hiveTelemetry("HIVE_PLAYER_ANIM %d %.2f %d\n",sequence,localActorPos[2],ground?1:0);}
    if(params->frametime>0&&params->frametime<.3f)localActorPhase=std::fmod(localActorPhase+params->frametime*(localActorSpeed>5.f?localActorSpeed/(36.f*.8f):.5f),1.f);

    if(params->frametime>0&&params->frametime<2){
        labFrameMs[labFrameCount++]=params->frametime*1000;
        if(labFrameCount==120){
            float sum=0;for(float v:labFrameMs)sum+=v;
            std::sort(labFrameMs,labFrameMs+120);
            hiveTelemetry("HIVE_ENGINE_PERF 120 %.2f %.2f\n",sum/120,labFrameMs[113]);
            labFrameCount=0;
        }
    }
    if(params->time-lastLabTelemetry<.15f)return;
    lastLabTelemetry=params->time;
    // Actual predicted engine position/angles, never invented by JS.
    hiveTelemetry("HIVE_LAB_POSE %.2f %.2f %.2f %.2f %.2f %d\n",
        params->simorg[0],params->simorg[1],params->simorg[2],
        params->cl_viewangles[0],params->cl_viewangles[1],params->onground);
    hiveTelemetry("HIVE_NATIVE_POSE %.2f %.2f %.2f %.2f %.2f %.2f %d\n",params->simorg[0],params->simorg[1],params->simorg[2],params->cl_viewangles[0],params->cl_viewangles[1],params->viewheight[2],params->onground);
}
void Hive_DrawActors(){
    drawLabLight();drawChapterLights();drawAtriumLights();drawAtriumFx();drawArrakisDust();drawArrakisWind();drawShiftFx();drawArrivalPermit();
    if(!enabled&&!nativeActors)return;
    drawAtmosphere();
    int loadedThisFrame=0;
    bool reportNpc=npcProbe&&chapterMode&&nativeActors&&gEngfuncs.GetClientTime()-npcProbeAt>=0.5f;
    if(reportNpc)npcProbeAt=gEngfuncs.GetClientTime();
    for(int i=0;i<kSlots;i++){
        Actor player;
        if(i==47&&storyThirdPerson&&!enabled&&cameraDistance>32.f){player.present=true;std::snprintf(player.model,sizeof(player.model),"models/hive/hive_player.mdl");for(int k=0;k<3;k++)player.position[k]=localActorPos[k];player.yaw=localActorYaw-90.f;player.sequence=localActorSequence;player.phase=localActorPhase;player.sampleTime=gEngfuncs.GetClientTime();}
        const Actor &a=player.present?player:i<kDynamic?active.actors[i]:staticActors[i-kDynamic];if(!a.present)continue;
        if(i>=kDynamic){
          const float* eye=renderEye();
          if(distanceSquared(a.position,eye)>1600*1600)continue;
        }
        cl_entity_t &e=visible[i];
        bool fresh=false;
        if(!e.model||std::strcmp(loadedName[i],a.model)){
            if(i>=kDynamic&&loadedThisFrame>=3)continue;
            int index=0;auto *model=gEngfuncs.CL_LoadModel(a.model,&index);
            // CL_LoadModel only recognizes server-precache slots. Locally
            // synthesized avatars have verified model paths but are not in that list.
            if(!model&&IEngineStudio.Mod_ForName){model=IEngineStudio.Mod_ForName(a.model,0);index=0;}
            if(!model)continue;
            ++loadedThisFrame;gEngfuncs.Con_Printf("HIVE_ACTOR_LOADED %s\n",a.model);
            e=cl_entity_t{};fresh=true;actorPhaseMask[i]=0;
            std::snprintf(loadedName[i],sizeof(loadedName[i]),"%s",a.model);
            e.model=model;e.index=1000+i;e.player=0;e.curstate.modelindex=index;e.curstate.scale=1;
            e.curstate.framerate=1;e.curstate.renderamt=255;e.curstate.animtime=gEngfuncs.GetClientTime();
        }
        if(e.curstate.sequence!=a.sequence){gEngfuncs.Con_Printf("HIVE_ACTOR_SEQUENCE %d %d\n",i,a.sequence);e.curstate.sequence=a.sequence;actorPhaseMask[i]=0;e.curstate.frame=0;e.curstate.animtime=gEngfuncs.GetClientTime();}
        if(a.phase>=0){
            const float now=gEngfuncs.GetClientTime();
            const float dt=std::max(0.f,std::min(.10f,now-actorRenderTime[i]));
            actorRenderTime[i]=now;
            // Explicitly drive the Studio frame, including renderers that
            // don't interpolate client-created ET_NORMAL entities.
            float phase=std::fmod(a.phase+std::max(0.f,std::min(.20f,now-a.sampleTime))*a.rate,1.f);
            e.curstate.frame=phase*256.f;e.curstate.animtime=now;e.curstate.framerate=0;
            const unsigned bit=1u<<std::min(3,static_cast<int>(phase*4.f));
            if(!(actorPhaseMask[i]&bit)){
                actorPhaseMask[i]|=bit;
                hiveTelemetry("HIVE_ACTOR_CLOCK %d %d %.2f\n",i,a.sequence,e.curstate.frame);
            }
            const float distance=distanceSquared(e.origin,a.position);
            const float blend=fresh||distance>144.f*144.f?1.f:1.f-std::exp(-dt/.048f);
            for(int k=0;k<3;k++){e.origin[k]+=(a.position[k]-e.origin[k])*blend;e.curstate.origin[k]=e.origin[k];}
            const float turn=std::remainder(a.yaw-e.angles[1],360.f);
            e.angles[1]=fresh?a.yaw:e.angles[1]+turn*blend;e.curstate.angles[1]=e.angles[1];
            const float tilt=std::remainder(a.pitch-e.angles[0],360.f);e.angles[0]=fresh?a.pitch:e.angles[0]+tilt*blend;e.curstate.angles[0]=e.angles[0];
        }else{
            e.curstate.framerate=1;
            for(int k=0;k<3;k++){e.origin[k]=a.position[k];e.curstate.origin[k]=a.position[k];}
            e.angles[1]=a.yaw;e.curstate.angles[1]=a.yaw;e.angles[0]=a.pitch;e.curstate.angles[0]=a.pitch;
        }
        const int submitted=gEngfuncs.CL_CreateVisibleEntity(ET_NORMAL,&e);
        if(reportNpc&&i<7)hiveTelemetry("HIVE_NPC_RENDER %d %.2f %.2f %.2f %d %d\n",i,e.origin[0],e.origin[1],e.origin[2],e.curstate.sequence,submitted);
    }
}
