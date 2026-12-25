"""Translate GFWList (LGPL-2.1) to a domain/IP ACL at build time."""
import base64, hashlib, ipaddress, re, sys
from pathlib import Path
from urllib.parse import urlsplit

raw = base64.b64decode(b''.join(Path(sys.argv[1]).read_bytes().split()),validate=True)
lines = raw.decode().splitlines()
assert lines[0].startswith('[AutoProxy')
print(next(x for x in lines if x.startswith('! Last Modified')), hashlib.sha256(raw).hexdigest())
proxy, direct, ips = set(), set(), set()
skipped = 0
for line in lines:
    x = line.strip()
    if not x or x.startswith(('!', '[')): continue
    exception = x.startswith('@@')
    if exception: x = x[2:]
    if x.startswith('/'):
        skipped += 1
        continue
    suffix = not (x.startswith('|') and not x.startswith('||'))
    x = x.lstrip('|')
    u = urlsplit(x if '://' in x else '//' + x)
    if u.path not in ('','/') or u.query or u.fragment or u.port:
        skipped += 1
        continue
    host = (u.hostname or '').rstrip('.').encode('idna').decode('ascii')
    if not re.fullmatch(r'[a-z0-9*.-]+',host) or not host.strip('*.'):
        skipped += 1
        continue
    try:
        ip = ipaddress.ip_address(host)
    except ValueError:
        rule = (r'(?:^|\.)' if suffix else '^') + host.replace('.',r'\.').replace('*','.*') + '$'
        (direct if exception else proxy).add(rule)
    else:
        if not exception: ips.add(str(ip))
proxy -= direct
assert len(proxy)>3000 and r'(?:^|\.)google\.com$' in proxy
print('Proxy, direct, IP, unsupported:',len(proxy),len(direct),len(ips),skipped)
Path(sys.argv[2]).write_text('\n'.join(['# https://github.com/gfwlist/gfwlist LGPL-2.1','[bypass_all]','[bypass_list]',*sorted(direct),'[proxy_list]',*sorted(ips),*sorted(proxy)])+'\n')
