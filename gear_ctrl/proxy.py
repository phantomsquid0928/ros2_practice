# -*- coding: utf-8 -*-
import asyncio, json, re, os, websockets
from typing import Any, Dict, Set, Optional, Union
from websockets.exceptions import ConnectionClosedOK, ConnectionClosedError

# ====== 설정 ======
UPSTREAM_HOST = '127.0.0.1'
UPSTREAM_PORT = 9090
LISTEN_HOST   = '0.0.0.0'
LISTEN_PORT   = 9091

# keepalive/버퍼
PING_INTERVAL = None
PING_TIMEOUT  = 120
CLOSE_TIMEOUT = 10
MAX_SIZE      = None
MAX_QUEUE     = None
JSON_PARSE_LIMIT = 256_000

ANNOUNCED: Set[str] = set()

PRINT_FIX   = True
WATCH_TOPICS = set(os.environ.get('WS_PROXY_WATCH',
                     '/InsnStatus,/GetTrafficLightStatus,/IntscnTL_topic').split(','))

SERVICE_NAME = '/Service_MoraiEventCmd'  # 통일: 실제 사용 중인 이름

print(f"[proxy] start: {__file__}", flush=True)

# ====== BSON 지원 ======
HAS_BSON = False
try:
    from bson import BSON
    from bson import loads as bson_loads, dumps as bson_dumps
    HAS_BSON = True
except Exception:
    try:
        from bson import BSON  # type: ignore
        HAS_BSON = True
        def bson_loads(b: bytes) -> Dict[str, Any]:
            return BSON(b).decode()
        def bson_dumps(d: Dict[str, Any]) -> bytes:
            return BSON.encode(d)
    except Exception:
        print("[warn] 'bson' 모듈이 없어 바이너리(BSON) 수정 불가. pip install pymongo 또는 pip install bson 필요.", flush=True)

try:
    from bson import decode_all as bson_decode_all  # type: ignore
except Exception:
    bson_decode_all = None

print(f"[proxy] HAS_BSON={HAS_BSON}", flush=True)

# ====== ROS2 introspection (옵션) ======
try:
    from rosidl_runtime_py.utilities import get_message
except Exception:
    def get_message(_): raise RuntimeError("rosidl_runtime_py unavailable")

topic_types: Dict[str, str] = {}

# ====== 빠른 문자열 치환: "seq" 제거 ======
_seq_num  = re.compile(r'"seq"\s*:\s*\d+\s*(,)?')
_seq_str  = re.compile(r'"seq"\s*:\s*"(?:\\.|[^"\\])*"\s*(,)?')
def strip_seq_anywhere_fast(s: str) -> str:
    if '"seq"' not in s:
        return s
    def _rm_seq(_m): return ''
    s = _seq_num.sub(_rm_seq, s)
    s = _seq_str.sub(_rm_seq, s)
    s = re.sub(r',\s*([}\]])', r'\1', s)
    return s

# ====== 서버 -> MORAI: /ctrl_cmd만 ROS1 키 리매핑 ======
# def fix_outgoing_to_client(payload: Union[str, bytes]):
#     if isinstance(payload, (bytes, bytearray)):
#         return payload
#     if len(payload) > JSON_PARSE_LIMIT:
#         return payload
#     try:
#         obj = json.loads(payload)
#     except Exception:
#         return payload

#     # service_response 변환은 s2c()에서 별도 수행

#     if obj.get('op') == 'publish' and obj.get('topic') == '/ctrl_cmd':
#         m = obj.get('msg')
#         if isinstance(m, dict) and 'longl_cmd_type' in m:
#             m['longlCmdType'] = m.pop('longl_cmd_type')
#         obj['msg'] = m
#         if PRINT_FIX:
#             pass
#             # print('[s2c] /ctrl_cmd remap:',
#                 #   {k: m.get(k) for k in ('longlCmdType','accel','brake','steering','velocity','acceleration')}, flush=True)
#         return json.dumps(obj, separators=(',', ':'))
    
#     if obj.get('op') == 'call_service':
#         m = obj.get('msg')
#         obj['msg'] = m
#     return payload

# s2c: rosbridge -> MORAI 로 내보낼 때 최종 포맷 보정
def fix_outgoing_to_client(payload: Union[str, bytes]):
    # 바이너리는 건드리지 않음
    if isinstance(payload, (bytes, bytearray)):
        return payload

    # 너무 큰 JSON은 통과
    if len(payload) > JSON_PARSE_LIMIT:
        return payload

    try:
        obj = json.loads(payload)
    except Exception:
        return payload

    # 1) 토픽: /ctrl_cmd -> ROS1 키로 스위즐
    #    (MORAI ROS1 CtrlCmd.msg: longlCmdType / accel / brake / steering / velocity / acceleration)
    #    https: // github.com/MORAI-Autonomous/MORAI-ROS_morai_msgs/blob/master/msg/CtrlCmd.msg
    if obj.get('op') == 'publish' and obj.get('topic') == '/ctrl_cmd':
        m = obj.get('msg')
        if isinstance(m, dict) and 'longl_cmd_type' in m:
            m['longlCmdType'] = m.pop('longl_cmd_type')
        obj['msg'] = m
        return json.dumps(obj, separators=(',', ':'))

    # 2) 서비스 응답: service_response -> 클라 호환 보강
    #    - lamps 키 카멜케이스화
    #    - values -> {"response": values} 래퍼 추가 (클라가 response.* 경로를 참조하는 경우 대비)
    if obj.get('op') == 'service_response':
        svc = obj.get('service') or ''
        if SERVICE_NAME in svc:
            values = obj.get('values') or {}
            if isinstance(values, dict):
                # 스네이크 -> 카멜
                _camelize_lamps(values)

                # 일부 MORAI 클라/버전 호환: response 래퍼 부여
                # (클라가 response.lamps.turnSignal 같은 경로를 기대하는 경우)
                obj['values'] = {'response': values}

            return json.dumps(obj, separators=(',', ':'))

    # 그 외는 그대로
    return payload

def parse_type_map(s: str) -> Dict[str, str]:
    m = {}
    if not s:
        return m
    for item in s.split(','):
        item = item.strip()
        if not item or ':' not in item:
            continue
        topic, typ = item.split(',', 1) if False else item.split(':', 1)
        topic = topic.strip()
        typ   = typ.strip()
        if '/msg/' not in typ and '/' in typ:
            pkg, name = typ.split('/', 1)
            typ = f"{pkg}/msg/{name}"
        m[topic] = typ
    return m

DEFAULT_TYPES = parse_type_map(os.environ.get('WS_PROXY_TYPES', ''))

# ====== 공통 유틸 ======
def fix_type_string(t: Any) -> Any:
    if not isinstance(t, str): return t
    if '/msg/' in t: return t
    if '/' in t:
        pkg, typ = t.split('/', 1)
        return f"{pkg}/msg/{typ}"
    return t

def fix_header_dict(h: Dict[str, Any]) -> Dict[str, Any]:
    h = dict(h)
    h.pop('seq', None)
    s = h.get('stamp')
    if isinstance(s, dict):
        if 'secs' in s or 'nsecs' in s:
            h['stamp'] = {'sec': int(s.get('secs', 0)), 'nanosec': int(s.get('nsecs', 0))}
        elif 'sec' in s and 'nsec' in s:
            h['stamp'] = {'sec': int(s['sec']), 'nanosec': int(s['nsec'])}
    return h

def deep_fix_headers(obj: Any) -> Any:
    if isinstance(obj, dict):
        new = {}
        for k, v in obj.items():
            if k == 'header' and isinstance(v, dict):
                new[k] = fix_header_dict(v)
            else:
                new[k] = deep_fix_headers(v)
        return new
    if isinstance(obj, list):
        return [deep_fix_headers(x) for x in obj]
    return obj

def nuke_all_seq_fields(obj: Any) -> Any:
    if isinstance(obj, dict):
        return {k: nuke_all_seq_fields(v) for k, v in obj.items() if k != 'seq'}
    if isinstance(obj, list):
        return [nuke_all_seq_fields(x) for x in obj]
    return obj

def allowed_fields_for(type_str: str) -> Optional[Set[str]]:
    try:
        cls = get_message(type_str)
        return set(cls.get_fields_and_field_types().keys())
    except Exception:
        return None

def strip_unknown_fields_top(msg: Any, type_str: Optional[str]) -> Any:
    if not (isinstance(msg, dict) and type_str):
        return msg
    allowed = allowed_fields_for(type_str)
    if not allowed:
        return msg
    return {k: v for k, v in msg.items() if k in allowed}

def normalize_rosbridge_obj(obj: Dict[str, Any]) -> Dict[str, Any]:
    try:
        op = obj.get('op')

        # --- [중요] service_response: values.response '유지' ---
        if op == 'service_response':
            svc = obj.get('service') or ''
            if SERVICE_NAME in svc:
                values = obj.get('values') or {}
                # ❌ 기존: values = values['response'] 로 '평탄화' 하던 코드 제거!
                # ✅ 올바름: response 래퍼가 없으면 '추가'만 한다.
                if isinstance(values, dict) and 'response' not in values:
                    values = {'response': values}
                    obj['values'] = values

                # lamps 키만 스네이크케이스화 (response 내부에서)
                resp = obj['values'].get('response')
                if isinstance(resp, dict):
                    _snakify_lamps(resp)

        # --- advertise/publish 기존 정규화 ---
        if op == 'advertise':
            if 'type' in obj:
                obj['type'] = fix_type_string(obj['type'])
            if 'topic' in obj and 'type' in obj:
                topic_types[obj['topic']] = obj['type']

        if op == 'publish':
            topic = obj.get('topic')
            t = obj.get('type') or topic_types.get(topic) or DEFAULT_TYPES.get(topic)
            if t:
                obj['type'] = fix_type_string(t)
                topic_types[topic] = obj['type']
            if topic in ('/tf', '/tf_static'):
                t = 'tf2_msgs/msg/TFMessage'
            if 'type' in obj:
                obj['type'] = fix_type_string(obj['type'])

            if 'msg' in obj:
                m = obj['msg']
                m = deep_fix_headers(m)
                m = nuke_all_seq_fields(m)
                m = strip_unknown_fields_top(m, t)
                obj['msg'] = m

    except Exception as e:
        if PRINT_FIX:
            print(f"[normalize] exception: {e}", flush=True)
        return obj

    return obj


def fix_message_json(payload: str) -> str:
    try:
        obj = json.loads(payload)
    except Exception:
        return payload
    obj = normalize_rosbridge_obj(obj)
    return json.dumps(obj, separators=(',', ':'))

# --- 바이너리 프레임 처리 ---
def _iter_bson_docs(blob: bytes):
    i = 0; n = len(blob)
    while i + 4 <= n:
        size = int.from_bytes(blob[i:i+4], 'little', signed=True)
        if size <= 0 or i + size > n:
            break
        yield blob[i:i+size]
        i += size
    if i == 0:
        yield blob

def looks_like_json_bytes(b: bytes) -> bool:
    h = b.lstrip()[:1]
    return h in (b'{', b'[')

def fix_binary_frame(blob: bytes) -> Union[bytes, str]:
    if HAS_BSON: #this code (bson) not works as they are all big
        try:
            docs = bson_decode_all(blob) if bson_decode_all else [bson_loads(ch) for ch in _iter_bson_docs(blob)]
            fixed_docs = []
            print(f'sz : {len(docs)}')
            for obj in docs:
                # === (C) 일반 publish/advertise 정규화(기존 로직) ===
                obj = normalize_rosbridge_obj(obj)
                print(f'obj : {obj}')

                # === (A) MORAI -> rosbridge : call_service 요청 보정 ===
                if obj.get('op') == 'call_service' and obj.get('service') == SERVICE_NAME:
                    print(f'call_service : {obj}')
                    args = obj.get('args') or {}
                    # 옛 클라 형태: {"args":{"request":{...}}} → 평탄화
                    if 'request' in args and isinstance(args['request'], dict):
                        args = args['request']
                        obj['args'] = args
                    # lamps 키 카멜→스네이크 (ROS2 규격)
                    _snakify_lamps(args)

                # === (B) MORAI -> rosbridge : service_response 보정 ===
                if obj.get('op') == 'service_response' and obj.get('service') == SERVICE_NAME:
                    print(f' service_resp : {obj}')
                    values = obj.get('values') or {}
                    # 옛 클라가 values에 {response:{...}} 형태로 줄 수 있음 → 래퍼 제거
                    if 'response' in values and isinstance(values['response'], dict):
                        values = values['response']
                        obj['values'] = values
                    # lamps 키 카멜→스네이크 (ROS2 규격)
                    _snakify_lamps(values)


                # publish 앞 advertise 자동주입(기존)
                if obj.get('op') == 'publish':
                    print(f' pub : {obj}')
                    tpc = obj.get('topic')
                    typ = obj.get('type') or DEFAULT_TYPES.get(tpc)
                    if tpc and typ and tpc not in ANNOUNCED:
                        adv = {'op': 'advertise', 'topic': tpc, 'type': fix_type_string(typ)}
                        fixed_docs.append(adv)
                        ANNOUNCED.add(tpc)

                fixed_docs.append(obj)

            return b''.join(bson_dumps(o) for o in fixed_docs)
        except Exception as e:
            pass
            # print(f'fked {e}' )
    # ... (JSON 바이트/그 외 경로는 기존 그대로) ...

    if looks_like_json_bytes(blob):
        # print(f'json, {blob}')
        try:
            s = blob.decode('utf-8', errors='ignore')
            if '"seq"' in s:
                s = strip_seq_anywhere_fast(s)
            if len(s) <= JSON_PARSE_LIMIT:
                s2 = fix_message_json(s)
            else:
                # print(f'parse limit...')
                s2 = s
            return s2
        except Exception:
            return blob
    return blob

# ====== 서비스 변환 유틸 ======
def _camelize_lamps(d: Dict[str, Any]) -> None:
    lamps = d.get('lamps')
    if isinstance(lamps, dict):
        if 'turn_signal' in lamps:
            lamps['turnSignal'] = lamps.pop('turn_signal')
        if 'emergency_signal' in lamps:
            lamps['emergencySignal'] = lamps.pop('emergency_signal')

def _snakify_lamps(d: Dict[str, Any]) -> None:
    lamps = d.get('lamps')
    if isinstance(lamps, dict):
        if 'turnSignal' in lamps:
            lamps['turn_signal'] = lamps.pop('turnSignal')
        if 'emergencySignal' in lamps:
            lamps['emergency_signal'] = lamps.pop('emergencySignal')

# ====== 파이프 ======
async def pipe(ws_client, ws_server):
    async def c2s():
        # MORAI -> rosbridge
        try:
            async for m in ws_client:
                # print(f'log c2s : {m}')
                if isinstance(m, (bytes, bytearray)):
                    out_any = fix_binary_frame(m)
                    await ws_server.send(out_any)
                    continue
                print('[fatal] : HERE, below must be obsolete')

                out = m
                if '"seq"' in out:
                    out = strip_seq_anywhere_fast(out)
                out2 = out if len(out) > JSON_PARSE_LIMIT else fix_message_json(out)

                # --- 서비스 호출 보정 ---
                try:
                    _obj = json.loads(out2)
                    print(f'log c2s : {_obj}')
                    if _obj.get('op') == 'call_service' and SERVICE_NAME in _obj.get('service') :
                        args = _obj.get('args') or {}
                        # print(f'log c2s : {args}')

                        # 오래된 클라: {"args":{"request":{...}}}
                        if 'request' in args and isinstance(args['request'], dict):
                            args = args['request']
                            _obj['args'] = args

                        # lamps 카멜→스네이크
                        _snakify_lamps(args)

                        out2 = json.dumps(_obj, separators=(',', ':'))

                    # publish 시 advertise 자동주입
                    if _obj.get('op') == 'publish':
                        tpc = _obj.get('topic')
                        typ = _obj.get('type') or DEFAULT_TYPES.get(tpc)
                        if tpc and typ and tpc not in ANNOUNCED:
                            adv = json.dumps({'op': 'advertise', 'topic': tpc, 'type': fix_type_string(typ)})
                            await ws_server.send(adv)
                            ANNOUNCED.add(tpc)
                except Exception:
                    pass

                await ws_server.send(out2)
        except (ConnectionClosedOK, ConnectionClosedError, asyncio.CancelledError):
            pass

    async def s2c():
        # rosbridge -> MORAI
        try:
            async for m in ws_server:
                if isinstance(m, (bytes, bytearray)):
                    await ws_client.send(m)
                else:
                    await ws_client.send(fix_outgoing_to_client(m))
        except (ConnectionClosedOK, ConnectionClosedError, asyncio.CancelledError):
            pass

    t1 = asyncio.create_task(c2s())
    t2 = asyncio.create_task(s2c())
    done, pending = await asyncio.wait({t1, t2}, return_when=asyncio.FIRST_EXCEPTION)
    for t in pending:
        t.cancel()

# ====== 서버 ======
async def handler(websocket, path=None):
    print(f"[proxy] client connected: {getattr(websocket, 'remote_address', None)} path={path}", flush=True)
    async with websockets.connect(
        f"ws://{UPSTREAM_HOST}:{UPSTREAM_PORT}",
        ping_interval=PING_INTERVAL,
        ping_timeout=PING_TIMEOUT,
        close_timeout=CLOSE_TIMEOUT,
        max_size=MAX_SIZE,
        max_queue=MAX_QUEUE,
        compression=None,
        open_timeout=5,
    ) as upstream:
        await pipe(websocket, upstream)

async def main():
    print(f"[proxy] JSON/BSON proxy on ws://{LISTEN_HOST}:{LISTEN_PORT} -> ws://{UPSTREAM_HOST}:{UPSTREAM_PORT}", flush=True)
    async with websockets.serve(
        handler, LISTEN_HOST, LISTEN_PORT,
        ping_interval=PING_INTERVAL,
        ping_timeout=PING_TIMEOUT,
        close_timeout=CLOSE_TIMEOUT,
        max_size=MAX_SIZE,
        max_queue=MAX_QUEUE,
        compression=None,
    ):
        await asyncio.Future()

if __name__ == '__main__':
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass
