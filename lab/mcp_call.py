import json, urllib.request, sys
BASE = sys.argv[1]
args = json.load(open(sys.argv[2]))
headers_extra = json.load(open(sys.argv[3])) if len(sys.argv) > 3 and sys.argv[3] != '-' else {}
def rpc(payload, sid=None, extra=None):
    h = {'Content-Type': 'application/json', 'Accept': 'application/json, text/event-stream'}
    if sid: h['mcp-session-id'] = sid
    if extra: h.update(extra)
    req = urllib.request.Request(BASE + '/mcp', json.dumps(payload).encode(), h)
    try:
        r = urllib.request.urlopen(req, timeout=60)
        body = r.read().decode()
        return r.status, dict(r.headers), body
    except urllib.error.HTTPError as e:
        return e.code, dict(e.headers), e.read().decode()
init = {"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2024-11-05","capabilities":{},"clientInfo":{"name":"fo-lab","version":"1.0"}}}
st, hd, body = rpc(init)
print("INIT status:", st)
sid = hd.get('mcp-session-id') or hd.get('Mcp-Session-Id')
call = {"jsonrpc":"2.0","id":2,"method":"tools/call","params":{"name":"run_evaluation_tests","arguments":args}}
st2, hd2, body2 = rpc(call, sid, headers_extra)
print("CALL status:", st2)
print("CALL body:", body2[:900])
open(sys.argv[4],'w').write(f"init_status={st}\ncall_status={st2}\n{body2}\n")
