from opn import OPN

o = OPN()
aliases = [
    {'enabled': '1', 'name': 'WEB_PORTS', 'type': 'port', 'content': '80,443',
     'description': 'TCP 80/443 (web)'},
    {'enabled': '1', 'name': 'DNS_NTP_PORTS', 'type': 'port', 'content': '53,123',
     'description': 'UDP 53/123 (DNS, NTP)'},
    {'enabled': '1', 'name': 'DMZ_APP_PORTS', 'type': 'port', 'content': '80,443,5201',
     'description': 'DMZ TCP 80/443/5201 (web, iperf3)'},
]
for a in aliases:
    r = o.post_json('/api/firewall/alias/addItem', {'alias': a})
    print(a['name'], r.status_code, r.text[:500])
r = o.post_json('/api/firewall/alias/reconfigure', {})
print('reconfigure', r.status_code, r.text[:500])
r = o.get('/api/firewall/alias/searchItem', params={'current': 1, 'rowCount': 100})
print('search', r.status_code, r.text[:1000])
