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
