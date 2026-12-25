"""Build the bypass list from the Android LAN list and china-operator-ip."""
from pathlib import Path
from ipaddress import ip_network
import sys, hashlib
acl, work = map(Path, sys.argv[1:])
out = acl / 'bypass-lan-china.acl'
networks = []
for version, file, minimum in [(4, 'china.txt', 2000), (6, 'china6.txt', 500)]:
    src = work / file
    entries = [ip_network(x.strip()) for x in src.read_text().splitlines() if x.strip()]
    if len(entries) < minimum or any(ip.version != version or ip.prefixlen < 8 for ip in entries):
        raise ValueError('Unexpected mainland network list')
    print(file, len(entries), hashlib.sha256(src.read_bytes()).hexdigest())
    networks.extend(map(str, entries))
lan = (acl / 'bypass-lan.acl').read_text().strip()
assert '[proxy_all]' in lan and '[bypass_list]' in lan
proxies = (acl / 'gfwlist.acl').read_text().split('[proxy_list]\n')[1]
out.write_text(lan + '\n# https://github.com/gaoyifan/china-operator-ip\n' +
               '\n'.join(networks) + '\n' + r'(?:^|\.)cn$' + '\n[proxy_list]\n' + proxies)
