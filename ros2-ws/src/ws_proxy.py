# -*- coding: utf-8 -*-
import asyncio, json, re, os, websockets
from typing import Any, Dict, Set, Optional, Union
from websockets.exceptions import ConnectionClosedOK, ConnectionClosedError

# ====== 설정 ======
UPSTREAM_HOST = '127.0.0.1'
UPSTREAM_PORT = 9090
LISTEN_HOST   = '0.0.0.0'
LISTEN_PORT   = 9091

# keepalive/버퍼 (카메라 등 대용량 대비)
PING_INTERVAL = None
PING_TIMEOUT  = 120
CLOSE_TIMEOUT = 10
MAX_SIZE      = None
MAX_QUEUE     = None
JSON_PARSE_LIMIT = 256_000   # 이보다 크면 파싱 생략(정규식만)

ANNOUNCED: Set[str] = set()

PRINT_FIX   = False  # 디버그
WATCH_TOPICS = set(os.environ.get('WS_PROXY_WATCH',
                     '/InsnStatus,/GetTrafficLightStatus,/IntscnTL_topic').split(','))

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

# decode_all(연속 BSON) 지원 확인
try:
    from bson import decode_all as bson_decode_all  # type: ignore
except Exception:
    bson_decode_all = None

print(f"[proxy] HAS_BSON={HAS_BSON}", flush=True)

# 동시 핸드셰이크 제한 (환경변수로 조절)
MAX_HANDSHAKES = int(os.environ.get('WS_PROXY_HANDSHAKES', '30'))
HANDSHAKE_SEM = asyncio.Semaphore(MAX_HANDSHAKES)

# 연결 재시도 설정
OPEN_TIMEOUT = float(os.environ.get('WS_PROXY_OPEN_TIMEOUT', '30'))  # 기본 30s
OPEN_RETRIES = int(os.environ.get('WS_PROXY_OPEN_RETRIES', '5'))     # 5회 시도

async def connect_upstream():
    """rosbridge(업스트림) 연결: 타임아웃 + 지수 백오프 재시도"""
    delay = 0.5
    for attempt in range(1, OPEN_RETRIES + 1):
        try:
            return await websockets.connect(
                f"ws://{UPSTREAM_HOST}:{UPSTREAM_PORT}",
                ping_interval=30,   # keepalive 권장
                ping_timeout=30,
                close_timeout=5,
                max_size=MAX_SIZE,
                max_queue=MAX_QUEUE,
                compression=None,
                open_timeout=OPEN_TIMEOUT,
            )
        except Exception as e:
            if attempt == OPEN_RETRIES:
                raise
            await asyncio.sleep(delay)
            delay = min(delay * 2, 5.0)

# ====== ROS2 introspection (옵션) ======
try:
    from rosidl_runtime_py.utilities import get_message
except Exception:
    def get_message(_): raise RuntimeError("rosidl_runtime_py unavailable")

topic_types: Dict[str, str] = {}

SERVICE_NAME = '/Service_MoraiEventCmd'  # MORAI 이벤트 서비스 고정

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

# ====== 빠른 문자열 치환: "seq": 123 또는 "seq":"123" 모두 제거 ======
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
def fix_outgoing_to_client(payload: Union[str, bytes]):
    # 바이너리는 건드리지 않음
    if isinstance(payload, (bytes, bytearray)):
        return payload

    if len(payload) > JSON_PARSE_LIMIT:
        return payload

    try:
        obj = json.loads(payload)
    except Exception:
        return payload

    # 1) /ctrl_cmd : ROS2 snake → ROS1 camel
    if obj.get('op') == 'publish' and obj.get('topic') == '/ctrl_cmd':
        m = obj.get('msg')
        if isinstance(m, dict) and 'longl_cmd_type' in m:
            m['longlCmdType'] = m.pop('longl_cmd_type')
        obj['msg'] = m
        return json.dumps(obj, separators=(',', ':'))

    # 2) service_response : values에 항상 {"response": {...}} 래퍼 + lamps 카멜케이스화
    if obj.get('op') == 'service_response':
        svc = obj.get('service') or ''
        if SERVICE_NAME in svc:
            values = obj.get('values') or {}
            if isinstance(values, dict):
                _camelize_lamps(values)  # 내부 키 카멜화
                # 래퍼 보장
                obj['values'] = {'response': values} if 'response' not in values else values
            return json.dumps(obj, separators=(',', ':'))

    return payload


def parse_type_map(s: str) -> Dict[str, str]:
    m = {}
    if not s:
        return m
    for item in s.split(','):
        item = item.strip()
        if not item or ':' not in item:
            continue
        topic, typ = item.split(':', 1)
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
    h.pop('seq', None)  # ROS2 Header엔 seq 없음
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
    op = obj.get('op')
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
            topic_types[topic] = obj['type']  # 기억

        if topic in ('/tf', '/tf_static'):
            t = 'tf2_msgs/msg/TFMessage'
        if 'type' in obj:
            obj['type'] = fix_type_string(obj['type'])
        if 'msg' in obj:
            m = obj['msg']
            m = deep_fix_headers(m)            # header 표준화(= seq 제거)
            m = nuke_all_seq_fields(m)         # 안전장치: 어디서든 'seq' 키 제거

            m = map_known_field_aliases(m, topic, obj.get('type'))

            m = strip_unknown_fields_top(m, t) # 최상위 불명 필드 제거
            obj['msg'] = m
            if PRINT_FIX and topic in WATCH_TOPICS:
                def header_keys(x):
                    try:    return set((x.get('header') or {}).keys())
                    except: return set()
                print(f"[fix] {topic} ({t}) header keys -> {header_keys(m)}", flush=True)
    return obj

# 파일 상단 유틸 근처에 추가
def map_known_field_aliases(msg: Any, topic: Optional[str], type_str: Optional[str]) -> Any:
    """특정 메시지에 대해 camelCase -> snake_case 필드 이름을 정규화."""
    if not isinstance(msg, dict):
        return msg
    t = (type_str or "").lower()
    tp = (topic or "").lower()

    # GPSMessage: eastOffset/northOffset -> east_offset/north_offset
    if ('gpsmessage' in t) or (tp == '/gps'):
        if 'eastOffset' in msg and 'east_offset' not in msg:
            msg['east_offset'] = msg.pop('eastOffset')
        if 'northOffset' in msg and 'north_offset' not in msg:
            msg['north_offset'] = msg.pop('northOffset')

    # 필요 시 다른 메시지도 여기에 추가 매핑
    return msg

def fix_message_json(payload: str) -> str:
    try:
        obj = json.loads(payload)
    except Exception:
        return payload
    if PRINT_FIX and obj.get('op') == 'publish' and obj.get('topic') in WATCH_TOPICS:
        try:
            hk = set(((obj.get('msg') or {}).get('header') or {}).keys())
        except Exception:
            hk = set()
        print(f"[json BEFORE] {obj.get('topic')} header keys: {hk}", flush=True)
    obj = normalize_rosbridge_obj(obj)
    return json.dumps(obj, separators=(',', ':'))

# --- 바이너리 프레임 처리: BSON or JSON 바이트 모두 커버 ---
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
    """바이너리 프레임을 BSON→정상화 or JSON 바이트→정상화(문자열 반환)"""
    # 1) BSON 경로
    if HAS_BSON:
        try:
            docs = bson_decode_all(blob) if bson_decode_all else [bson_loads(ch) for ch in _iter_bson_docs(blob)]
            fixed_docs = []
            changed = False
            for obj in docs:
                if PRINT_FIX and obj.get('op') == 'publish' and obj.get('topic') in WATCH_TOPICS:
                    hk = set(((obj.get('msg') or {}).get('header') or {}).keys())
                    print(f"[bson BEFORE] {obj.get('topic')} header keys: {hk}", flush=True)
                before = json.dumps(obj, default=str) if PRINT_FIX else None
                obj = normalize_rosbridge_obj(obj)
                # === MORAI -> rosbridge : call_service 요청 보정 ===
                if obj.get('op') == 'call_service' and SERVICE_NAME in (obj.get('service') or ''):
                    args = obj.get('args') or {}
                    # 오래된 클라: {"args":{"request":{...}}} → 평탄화
                    if isinstance(args, dict) and 'request' in args and isinstance(args['request'], dict):
                        args = args['request']
                        obj['args'] = args
                    # lamps 카멜 → 스네이크 (ROS2 규격)
                    if isinstance(args, dict):
                        _snakify_lamps(args)

                # === MORAI -> rosbridge : service_response 보정 ===
                if obj.get('op') == 'service_response' and SERVICE_NAME in (obj.get('service') or ''):
                    values = obj.get('values') or {}
                    # 어떤 클라/버전은 values={"response":{...}} 로 줌 → rosbridge 쪽은 평탄화된 dict가 편함
                    if isinstance(values, dict) and 'response' in values and isinstance(values['response'], dict):
                        values = values['response']
                        obj['values'] = values
                    # lamps 카멜 → 스네이크 (ROS2 규격)
                    if isinstance(values, dict):
                        _snakify_lamps(values)

                # === publish 앞 advertise 자동 주입 (그대로 유지) ===
                if obj.get('op') == 'publish':
                    tpc = obj.get('topic')
                    typ = obj.get('type') or DEFAULT_TYPES.get(tpc)
                    if tpc and typ and tpc not in ANNOUNCED:
                        adv = {'op': 'advertise', 'topic': tpc, 'type': fix_type_string(typ)}
                        fixed_docs.append(adv)
                        ANNOUNCED.add(tpc)
                after  = json.dumps(obj, default=str) if PRINT_FIX else None
                if before != after:
                    changed = True
                if PRINT_FIX and obj.get('op') == 'publish' and obj.get('topic') in WATCH_TOPICS:
                    hk = set(((obj.get('msg') or {}) .get('header') or {}).keys())
                    print(f"[bson AFTER ] {obj.get('topic')} header keys: {hk}", flush=True)
                
                if obj.get('op') == 'publish':
                    tpc = obj.get('topic')
                    # publish에 type이 없으면 DEFAULT_TYPES에서 보강 시도
                    typ = obj.get('type') or DEFAULT_TYPES.get(tpc)
                    if tpc and typ and tpc not in ANNOUNCED:
                        adv = {'op': 'advertise', 'topic': tpc, 'type': fix_type_string(typ)}
                        fixed_docs.append(adv)  # publish '앞'에 advertise를 먼저 넣는다
                        ANNOUNCED.add(tpc)
                        if PRINT_FIX:
                            print(f"[proxy] injected advertise (bin) {tpc} {typ}", flush=True)
                
                fixed_docs.append(obj)
            out = b''.join(bson_dumps(o) for o in fixed_docs)
            if PRINT_FIX:
                print("[proxy] BIN cleaned" if changed else "[proxy] BIN unchanged", flush=True)
            return out
        except Exception:
            # BSON 해석 실패 → 아래 JSON 바이트 시도
            pass

    # 2) JSON 바이트 경로
    if looks_like_json_bytes(blob):
        try:
            s = blob.decode('utf-8', errors='ignore')
            had_seq = '"seq"' in s
            if had_seq:
                s = strip_seq_anywhere_fast(s)
            if len(s) <= JSON_PARSE_LIMIT:
                s2 = fix_message_json(s)
            else:
                s2 = s
            if PRINT_FIX:
                print("[proxy] BIN→TEXT json cleaned=", '"seq"' not in s2, flush=True)
            return s2  # 문자열로 보내 텍스트 프레임 처리
        except Exception:
            return blob

    # 3) 그 외 포맷은 그대로
    return blob

# ====== 파이프 ======
async def pipe(ws_client, ws_server):
    async def c2s():
        # MORAI -> rosbridge
        try:
            async for m in ws_client:
                if isinstance(m, (bytes, bytearray)):
                    if PRINT_FIX:
                        print(f"[proxy] IN bin: {len(m)} bytes", flush=True)
                    out_any = fix_binary_frame(m)
                    await ws_server.send(out_any)  # bytes or str 모두 허용
                    continue

                # 텍스트(JSON)
                had_seq = '"seq"' in m
                out = m
                if had_seq:
                    out = strip_seq_anywhere_fast(out)
                if len(out) <= JSON_PARSE_LIMIT:
                    out2 = fix_message_json(out)
                else:
                    out2 = out
                if PRINT_FIX and had_seq:
                    print("[proxy] JSON seq removed? ", '"seq"' not in out2, flush=True)
                # 자동 advertise 주입
                try:
                    _obj = json.loads(out2)
                    if _obj.get('op') == 'publish':
                        tpc = _obj.get('topic')
                        typ = _obj.get('type') or DEFAULT_TYPES.get(tpc)
                        if tpc and typ and tpc not in ANNOUNCED:
                            adv = json.dumps({'op': 'advertise', 'topic': tpc, 'type': fix_type_string(typ)})
                            await ws_server.send(adv)
                            ANNOUNCED.add(tpc)
                            if PRINT_FIX:
                                print(f"[proxy] injected advertise {tpc} {typ}", flush=True)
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
    # 동시 핸드셰이크 제한: 업스트림(rosbridge) 과부하 방지
    
    try:
        async with HANDSHAKE_SEM:
            upstream = await connect_upstream()
    except Exception as e:
        print(f"[proxy] upstream connect failed: {e}", flush=True)
        try:
            await websocket.close()
        finally:
            return
    # 정상 연결되면 파이프 시작
    async with upstream:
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
