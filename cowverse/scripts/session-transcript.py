import json, sys
raw = open(sys.argv[1], encoding='utf-8').read()
s = raw.find('{'); d = json.loads(raw[s:raw.rfind('}') + 1])
evs = d['ccr']['data'] if 'ccr' in d else d['data']
mode = sys.argv[2] if len(sys.argv) > 2 else 'user'
lim = int(sys.argv[3]) if len(sys.argv) > 3 else 3000
print(f"# events={len(evs)} first={d.get('ccr',d).get('first_id')} has_more={d.get('ccr',d).get('has_more')}")
for e in evs:
    kind = next((k for k in e if k not in ('created_at',)), None)
    body = e.get(kind) or {}
    inner = body.get('internal_anthropic_catchall', body)
    msg = inner.get('message') if isinstance(inner, dict) else None
    if not isinstance(msg, dict):
        if kind == 'result' and mode != 'user':
            r = inner.get('result') if isinstance(inner, dict) else None
            if r: print(f"--- result {e['created_at']}\n{str(r)[:lim]}\n")
        continue
    content = msg.get('content')
    texts = []
    if isinstance(content, str): texts.append(content)
    elif isinstance(content, list):
        for c in content:
            if isinstance(c, dict) and c.get('type') == 'text': texts.append(c['text'])
    if not texts: continue
    t = '\n'.join(texts).strip()
    if kind == 'user' and (t.startswith('<system-reminder>') or t.startswith('[SYSTEM') or t.startswith('<task-notification')): continue
    if mode == 'user' and kind != 'user': continue
    print(f"--- {kind} {e['created_at']}\n{t[:lim]}\n")
