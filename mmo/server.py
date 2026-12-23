"""Private LAN prototype. Never trusts client position or HTML."""
from aiohttp import web, WSMsgType
from quests import init_quests, interact_quest
from npcs import npc_roster, interact_npc
from pathlib import Path
import asyncio, json, math, secrets, time, argparse, contextlib, os, hmac
ROOT = Path(__file__).parent / 'client'
WORLD = json.loads((ROOT / 'world.json').read_text())
OBSTACLES = WORLD['buildings'] + WORLD['barriers'] + WORLD.get('props', [])
TICK = .05
SPEED = 4.2
RUN_SPEED = 7.0
GRAVITY = 15.0
JUMP_SPEED = 5.4
LIMIT = 12
CODE = os.environ.get('GAME_ACCESS_CODE', '')
SCHEMA = json.loads((ROOT.parent / 'appearance-schema.json').read_text())
ATELIER = ROOT.parent.parent
COLORS = {'amber','crimson','steel','jade'}
RADIUS = .45
PLAYERS = web.AppKey('players', dict)
HIVE_AUTH_SECRET=web.AppKey('hive_auth_secret', bytes)
HIVE_AUTH_ATTEMPTS=web.AppKey('hive_auth_attempts', dict)
HIVE_COOKIE='hive_preview'
HOSTED=bool(os.environ.get('RENDER') or os.environ.get('HIVE_REQUIRE_ACCESS'))
XASH_DEFAULT=os.environ.get('HIVE_XASH_DEFAULT')=='1'
SECURE_PREVIEW_COOKIE=os.environ.get('HIVE_COOKIE_SECURE')=='1' or bool(os.environ.get('RENDER'))

def clear(x,z):
    return abs(x) <= WORLD['size']/2-RADIUS and abs(z) <= WORLD['size']/2-RADIUS and all(
        abs(x-bx)>w/2+RADIUS or abs(z-bz)>d/2+RADIUS for bx,bz,w,d,_ in OBSTACLES)
def step(p,dt):
    p.setdefault('y',0.0); p.setdefault('vy',0.0)
    p.setdefault('kneeling',False); p.setdefault('running',False)
    dx,dz = p['move']
    norm = math.hypot(dx,dz)
    if norm > 1: dx,dz = dx/norm,dz/norm
    if p['kneeling']: dx=dz=0
    if math.hypot(dx,dz)>.01: p['yaw']=math.atan2(dx,dz)
    x,z = p['x'], p['z']
    sp = RUN_SPEED if p['running'] else SPEED
    if clear(x+dx*sp*dt,z): x+=dx*sp*dt
    if clear(x,z+dz*sp*dt): z+=dz*sp*dt
    moved=math.hypot(x-p['x'],z-p['z'])>.001
    p['x'],p['z']=x,z
    if p.get('jump_pending') and p['y']<=.001 and not p['kneeling']:
        p['vy']=JUMP_SPEED
    p['jump_pending']=False
    if p['y']>0 or p['vy']>0:
        p['vy']-=GRAVITY*dt
        p['y']+=p['vy']*dt
        if p['y']<=0: p['y']=p['vy']=0.0
    p['pose']='jump' if p['y']>0 else 'kneel' if p['kneeling'] else 'run' if moved and p['running'] else 'walk' if moved else 'idle'


def normalize_appearance(value):
    out = dict(SCHEMA['defaults'])
    if isinstance(value,dict):
        for k,r in SCHEMA['fields'].items():
            v=value.get(k)
            if type(v) in (float,int) and abs(v)<=1000000 and math.isfinite(v):
                out[k]=max(r['min'],min(r['max'],v))
        for k,options in SCHEMA['options'].items():
            v=value.get(k)
            if isinstance(v,str) and v in options: out[k]=v
    return out

def public(p, include_appearance):
    out={k:p[k] for k in ('id','name','color','x','z','yaw','y','pose')}
    if include_appearance: out['appearance']=p['appearance']
    return out

async def ticker(app):
    previous_roster=()
    while True:
        await asyncio.sleep(TICK)
        now=time.monotonic()
        players=list(app[PLAYERS].values())
        for p in players:
            if now-p['input_at']>.35: p['move']=(0,0)
            step(p,TICK)
        roster=tuple(p['id'] for p in players)
        packet=json.dumps({'type':'state','players':[public(p, roster!=previous_roster) for p in players]},ensure_ascii=False)
        previous_roster=roster
        async def send(p):
            try: await asyncio.wait_for(p['ws'].send_str(packet),.2)
            except (ConnectionError,asyncio.TimeoutError):
                await p['ws'].close()
        if players: await asyncio.gather(*(send(p) for p in players),return_exceptions=True)

async def connection(req):
    app=req.app
    if len(app[PLAYERS])>=LIMIT: raise web.HTTPServiceUnavailable(text='Сервер заполнен')
    origin=req.headers.get('Origin')
    if origin and origin not in ('http://'+req.host,'https://'+req.host):
        raise web.HTTPForbidden(text='Недопустимый Origin')
    ws=web.WebSocketResponse(heartbeat=20,max_msg_size=4096,compress=False)
    await ws.prepare(req)
    id=secrets.token_hex(6)
    p=None
    try:
        # handshake. Private LAN demo: no account system yet.
        first=await ws.receive(timeout=10)
        if first.type!=WSMsgType.TEXT: return ws
        try: d=json.loads(first.data)
        except (ValueError,TypeError): return ws
        if not isinstance(d,dict) or d.get('type')!='join': return ws
        if CODE:
            attempt=d.get('accessCode')
            if not isinstance(attempt,str) or len(attempt)>128 or not hmac.compare_digest(attempt.encode(),CODE.encode()):
                await ws.send_json({'type':'denied','message':'Неверный код доступа к сектору.'})
                return ws
        name=d.get('name')
        color=d.get('color')
        if not isinstance(name,str): name='Странник'
        name=' '.join(name.split())[:22] or 'Странник'
        if not isinstance(color,str) or color not in COLORS: color='amber'
        if len(app[PLAYERS])>=LIMIT: return ws
        x,z=WORLD['spawn']
        p={'id':id,'name':name,'color':color,'x':x,'z':z,'yaw':0,
           'appearance':normalize_appearance(d.get('appearance')),
           'y':0.0,'vy':0.0,'pose':'idle','kneeling':False,'running':False,
           'move':(0,0),'input_at':0,'chat_at':0,'rate_start':time.monotonic(),'count':0,'ws':ws}
        app[PLAYERS][id]=p
        await ws.send_json({'type':'welcome','id':id,'tick':TICK})
        await ws.send_json(init_quests(p))
        await ws.send_json(npc_roster())
        async for msg in ws:
            if msg.type!=WSMsgType.TEXT: continue
            now=time.monotonic()
            if now-p['rate_start']>=1: p['rate_start']=now; p['count']=0
            p['count']+=1
            if p['count']>60: await ws.close(code=1008); break
            try: d=json.loads(msg.data)
            except (ValueError,TypeError): continue
            if not isinstance(d,dict): continue
            if d.get('type')=='move':
                a,b=d.get('dx'),d.get('dz')
                if all(type(t) in (float,int) and abs(t)<=1 and math.isfinite(t) for t in (a,b)):
                    p['move']=(a,b);p['input_at']=now;p['running']=d.get('run') is True
                    if abs(a)+abs(b)>.01 and p['kneeling']: p['kneeling']=False
            elif d.get('type')=='action':
                action=d.get('action')
                if action=='jump' and p['y']<=.001 and not p['kneeling']: p['jump_pending']=True
                elif action=='kneel' and p['y']<=.001:
                    p['kneeling']=not p['kneeling'];p['move']=(0,0)
            elif d.get('type')=='quest':
                await ws.send_json(interact_quest(p,d.get('target')))
            elif d.get('type')=='npc':
                await ws.send_json(interact_npc(p,d.get('id'),d.get('choice')))
            elif d.get('type')=='chat':
                t=d.get('text')
                if isinstance(t,str) and now-p['chat_at']>=.6:
                    t=' '.join(t.split())[:200]
                    if t:
                        p['chat_at']=now
                        packet={'type':'chat','id':p['id'],'name':p['name'],'text':t}
                        await asyncio.gather(*(o['ws'].send_json(packet) for o in list(app[PLAYERS].values())),return_exceptions=True)
    except (asyncio.TimeoutError,ConnectionError): pass
    finally:
        if p: app[PLAYERS].pop(id,None)
        await ws.close()
    return ws

async def background(app):
    task=asyncio.create_task(ticker(app))
    yield
    task.cancel()
    with contextlib.suppress(asyncio.CancelledError): await task

def create_app():
    app=web.Application(client_max_size=16_384)
    app[PLAYERS]={}
    app[HIVE_AUTH_SECRET]=secrets.token_bytes(32)
    app[HIVE_AUTH_ATTEMPTS]={}
    app.cleanup_ctx.append(background)
    app.router.add_get('/ws',connection)
    async def original(req): return web.FileResponse(ROOT/'index.html', headers={'Cache-Control':'no-cache, must-revalidate'})
    async def index(req):
        if XASH_DEFAULT: raise web.HTTPFound('/xash/?online=1')
        return await original(req)
    async def editor(req): return web.FileResponse(ATELIER/'index.html')
    async def health(req):
        if XASH_DEFAULT and not all((ROOT.parent/'xash'/name).is_file() for name in ('view/runtime/hive_client.wasm','.build/hive_sector_07_art.bsp','.build/art/manifest.json')):
            raise web.HTTPServiceUnavailable(text='WASM assets not prepared')
        return web.Response(text='ok')
    # Xash routes remain separate from the original client; production can select it as root.
    xash = ROOT.parent / 'xash'
    def has_preview_access(req):
        if not HOSTED:return True
        token=req.cookies.get(HIVE_COOKIE,'')
        if len(token)>150:return False
        try: expiry,signature=token.split('.',1); expires=int(expiry)
        except (ValueError,TypeError):return False
        if expires<time.time():return False
        expected=hmac.new(req.app[HIVE_AUTH_SECRET],expiry.encode(),'sha256').hexdigest()
        return hmac.compare_digest(expected,signature)
    async def xash_auth(req):
        if not HOSTED:return web.json_response({'ok':True})
        if not CODE:raise web.HTTPServiceUnavailable(text='Не настроен код доступа')
        # Rate-limit invalid attempts without storing submitted codes.
        now=time.monotonic();ip=req.remote or 'unknown';attempts=req.app[HIVE_AUTH_ATTEMPTS]
        for old,(start,_) in list(attempts.items()):
            if now-start>60:attempts.pop(old,None)
        first,count=attempts.get(ip,(now,0))
        if count>=8:raise web.HTTPTooManyRequests(text='Повторите попытку через минуту')
        try:body=await req.json();attempt=body.get('code') if isinstance(body,dict) else None
        except ValueError:attempt=None
        if not isinstance(attempt,str) or len(attempt)>128 or not hmac.compare_digest(CODE.encode(),attempt.encode()):
            attempts[ip]=(first,count+1);raise web.HTTPUnauthorized(text='Неверный код сектора')
        attempts.pop(ip,None);expiry=str(int(time.time()+8*3600))
        signature=hmac.new(req.app[HIVE_AUTH_SECRET],expiry.encode(),'sha256').hexdigest()
        response=web.json_response({'ok':True})
        response.set_cookie(HIVE_COOKIE,expiry+'.'+signature,max_age=8*3600,httponly=True,secure=SECURE_PREVIEW_COOKIE or req.secure,samesite='Strict',path='/xash/')
        return response
    async def xash_index(req): return web.FileResponse(xash/'view/index.html')
    async def xash_map(req):
        if not has_preview_access(req): raise web.HTTPUnauthorized(text='Введите код сектора')
        name=req.match_info.get('mapname','hive_sector_07.bsp')
        if name not in {'hive_sector_07.bsp','hive_sector_07_art.bsp','hive_sector_07_rpg.bsp'}: raise web.HTTPNotFound()
        path=xash/'.build'/name
        if not path.is_file(): raise web.HTTPNotFound(text='Сначала соберите BSP: python mmo/xash/build_map.py --tools PATH')
        return web.FileResponse(path)
    async def xash_runtime(req):
        # Allow only the prepared browser runtime filenames, never upstream source or arbitrary files.
        name=req.match_info['name']
        if name not in {'hive.js','model-export.js','hive_client.wasm','xash.wasm','filesystem_stdio.wasm','libref_webgl2.wasm','libmenu.wasm','hl_emscripten_wasm32.wasm','client_emscripten_wasm32.wasm','extras.pk3','demo.zip'}: raise web.HTTPNotFound()
        path=xash/'view/runtime'/name
        if not path.is_file(): raise web.HTTPNotFound(text='Сначала подготовьте runtime: npm run hive:xash:prepare')
        if HOSTED and name=='demo.zip': raise web.HTTPNotFound(text='Не размещаем игровые данные Valve')
        if name not in {'hive.js','model-export.js'} and not has_preview_access(req): raise web.HTTPUnauthorized(text='Введите код сектора')
        return web.FileResponse(path)
    app.router.add_get('/xash/',xash_index)
    async def campaign_css(req): return web.FileResponse(xash/'view/campaign.css')
    app.router.add_get('/xash/campaign.css',campaign_css)
    app.router.add_post('/xash/auth',xash_auth)
    async def xash_art(req):
        if not has_preview_access(req): raise web.HTTPUnauthorized(text='Введите код сектора')
        name=req.match_info['name']
        if not (name=='manifest.json' or (name.startswith('art_') and name.endswith('.mdl') and name[4:-4].isdigit() and len(name)==10)): raise web.HTTPNotFound()
        path=xash/'.build/art'/name
        if not path.is_file(): raise web.HTTPNotFound()
        return web.FileResponse(path)
    app.router.add_get(r'/xash/{mapname:hive_sector_07(?:_art|_rpg)?\.bsp}',xash_map)
    app.router.add_get('/xash/art/{name}',xash_art)
    async def xash_avatar(req):
        if not has_preview_access(req): raise web.HTTPUnauthorized(text='Введите код сектора')
        name=req.match_info['name']
        if not (name=='manifest.json' or (name.startswith('a_') and name.endswith('.mdl') and len(name)==26 and all(c in '0123456789abcdef' for c in name[2:-4]))): raise web.HTTPNotFound()
        path=xash/'.build/avatars'/name
        if not path.is_file(): raise web.HTTPNotFound()
        return web.FileResponse(path)
    app.router.add_get('/xash/avatars/{name}',xash_avatar)
    app.router.add_get('/xash/runtime/{name}',xash_runtime)
    app.router.add_get('/',index)
    app.router.add_get('/original/',original)
    app.router.add_get('/health',health)
    app.router.add_get('/atelier/',editor)
    app.router.add_get('/atelier/v05/',editor)
    app.router.add_get('/atelier/v08/',editor)
    app.router.add_get('/atelier/v09/',editor)
    app.router.add_get('/atelier/v10/',editor)
    app.router.add_static('/atelier/v10/src',ATELIER/'src',show_index=False)
    app.router.add_static('/assets/v10',ROOT,show_index=False)
    app.router.add_static('/atelier/v09/src',ATELIER/'src',show_index=False)
    app.router.add_static('/assets/v09',ROOT,show_index=False)
    app.router.add_static('/atelier/v08/src',ATELIER/'src',show_index=False)
    app.router.add_static('/assets/v08',ROOT,show_index=False)
    app.router.add_static('/atelier/v07b/src',ATELIER/'src',show_index=False)
    app.router.add_static('/atelier/v07/src',ATELIER/'src',show_index=False)
    app.router.add_static('/atelier/v05/src',ATELIER/'src',show_index=False)
    app.router.add_static('/atelier/src',ATELIER/'src',show_index=False)
    app.router.add_static('/assets/v07b',ROOT,show_index=False)
    app.router.add_static('/assets/v07',ROOT,show_index=False)
    app.router.add_static('/assets/v06',ROOT,show_index=False)
    app.router.add_static('/assets/v05',ROOT,show_index=False)
    app.router.add_static('/assets/v04b',ROOT,show_index=False)
    app.router.add_static('/assets/v04',ROOT,show_index=False)
    app.router.add_static('/assets',ROOT,show_index=False)
    return app
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--host',default='127.0.0.1')
    parser.add_argument('--port',type=int,default=int(os.environ.get('PORT','8766')))
    if HOSTED and not CODE: raise RuntimeError('Set GAME_ACCESS_CODE before publishing this test sector.')
    args=parser.parse_args()
    web.run_app(create_app(),host=args.host,port=args.port)
