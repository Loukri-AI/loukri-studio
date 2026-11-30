"""Minimal client for the Edits app's local MCP server.

The bearer token is never stored here. It is read, in order, from:
  1. the EDITS_MCP_TOKEN environment variable
  2. ~/.claude.json -> mcpServers.edits.headers.Authorization (set up by /reels:start)

Usage from Python:   from edits_mcp import call;  call('clips')
Usage from a shell:  python3 edits_mcp.py clips '{}'
"""
import itertools
import json
import os
import sys
import urllib.request

URL = os.environ.get('EDITS_MCP_URL', 'http://127.0.0.1:19501/mcp')


def _auth():
    tok = os.environ.get('EDITS_MCP_TOKEN')
    if tok:
        return tok if tok.lower().startswith('bearer ') else f'Bearer {tok}'
    cfg = os.path.expanduser('~/.claude.json')
    try:
        servers = json.load(open(cfg)).get('mcpServers', {})
    except (OSError, ValueError):
        servers = {}
    for name in ('edits',):
        hdr = (servers.get(name) or {}).get('headers') or {}
        if hdr.get('Authorization'):
            return hdr['Authorization']
    sys.exit('Edits MCP token not found: run /reels:start, or set EDITS_MCP_TOKEN.')


_HEADERS = {'Authorization': _auth(), 'Content-Type': 'application/json',
            'Accept': 'application/json, text/event-stream'}
_ids = itertools.count(10)


def rpc(method, params=None):
    body = {'jsonrpc': '2.0', 'id': next(_ids), 'method': method}
    if params is not None:
        body['params'] = params
    req = urllib.request.Request(URL, json.dumps(body).encode(), _HEADERS)
    raw = urllib.request.urlopen(req, timeout=300).read().decode()
    if raw.startswith(('event:', 'data:')):
        raw = [ln[5:] for ln in raw.splitlines() if ln.startswith('data:')][-1]
    return json.loads(raw)


def call(name, **args):
    d = rpc('tools/call', {'name': name, 'arguments': args})
    if 'error' in d:
        return {'ERROR': d['error']}
    res = d['result']
    txt = ''.join(c.get('text', '') for c in res.get('content', []) if c.get('type') == 'text')
    try:
        out = json.loads(txt)
    except ValueError:
        out = txt
    return {'ERROR': out} if res.get('isError') else out


def tools():
    return rpc('tools/list')['result']['tools']


def ok(r, what):
    """Print a one-line warning when a call failed, and pass the result through."""
    if isinstance(r, dict) and (r.get('ERROR') or r.get('ok') is False):
        print('  !!', what, json.dumps(r)[:300])
    return r


def wait_export(path, poll=3):
    call('export', path=path)
    while True:
        s = call('exportStatus')
        if s.get('state') in ('complete', 'failed', 'error'):
            return s['state']
        import time
        time.sleep(poll)


if __name__ == '__main__':
    o = call(sys.argv[1], **(json.loads(sys.argv[2]) if len(sys.argv) > 2 else {}))
    print(o if isinstance(o, str) else json.dumps(o, indent=1))
