import json
"""KalkanFW güvenlik duvarı kural setini ve WAN DNAT kuralını OPNsense API ile uygular."""
from opn import OPN

o = OPN()

def add_filter_rule(rule):
    r = o.post_json('/api/firewall/filter/addRule', {'rule': rule})
    print('ADD', rule['description'], '->', r.status_code, r.text[:600])
    return r

def base_rule(seq, iface, proto, src, dst, desc, dport=None, icmptype=None, log='0', extra=None):
    rule = {
        'enabled': '1',
        'statetype': 'keep',
        'sequence': str(seq),
        'action': 'pass',
        'quick': '1',
        'interfacenot': '0',
        'interface': iface,
        'direction': 'in',
        'ipprotocol': 'inet',
        'protocol': proto,
        'source_net': src,
        'source_not': '0',
        'destination_net': dst,
        'destination_not': '0',
        'log': log,
        'description': desc,
    }
    if dport:
        rule['destination_port'] = dport
    if icmptype:
        rule['icmptype'] = icmptype
    if extra:
        rule.update(extra)
    return rule

rules = [
    base_rule(1, 'lan', 'tcp', 'lan', 'any', 'LAN-WAN web (WEB_PORTS)', dport='WEB_PORTS'),
    base_rule(2, 'lan', 'udp', 'lan', 'any', 'LAN-WAN DNS/NTP (DNS_NTP_PORTS)', dport='DNS_NTP_PORTS'),
    base_rule(3, 'lan', 'icmp', 'lan', 'any', 'LAN-WAN ping (ICMP echo)', icmptype='echoreq'),
    base_rule(4, 'lan', 'tcp', 'lan', 'opt1', 'LAN-DMZ web/iperf (DMZ_APP_PORTS)', dport='DMZ_APP_PORTS'),
    base_rule(5, 'lan', 'icmp', 'lan', 'opt1', 'LAN-DMZ ping (ICMP echo)', icmptype='echoreq'),
    base_rule(6, 'opt1', 'tcp', 'opt1', 'any', 'DMZ-WAN web (WEB_PORTS)', dport='WEB_PORTS'),
    base_rule(7, 'opt1', 'udp', 'opt1', 'any', 'DMZ-WAN DNS/NTP (DNS_NTP_PORTS)', dport='DNS_NTP_PORTS'),
    base_rule(8, 'wan', 'tcp', 'any', '192.168.20.10', 'WAN-DMZ web publish TCP 80', dport='80', log='1',
              extra={'max-src-conn': '500', 'max-src-conn-rate': '100', 'max-src-conn-rates': '60'}),
    base_rule(9, 'lan', 'tcp', '192.168.10.2', '(self)', 'LAN admin SSH to firewall (host .2)', dport='22', log='1'),
]

# Mevcut kuralları getir
r = o.get('/api/firewall/filter/searchRule', params={'current': 1, 'rowCount': 200})
data = r.json()
existing = {row.get('description', ''): row for row in data.get('rows', [])}
print('existing rule count', len(existing))

ok_all = True
for rule in rules:
    if rule['description'] in existing:
        print('SKIP existing', rule['description'])
        continue
    r = add_filter_rule(rule)
    if '"result":"saved"' not in r.text:
        ok_all = False

if not ok_all:
    print('RULE ADD FAILED - not deleting defaults')
    raise SystemExit(1)

# Varsayılan LAN kurallarını yalnızca özel kurallar eklendikten sonra kaldır
for desc in ('Default allow LAN to any rule', 'Default allow LAN IPv6 to any rule'):
    if desc in existing:
        uuid = existing[desc]['uuid']
        r = o.post_json('/api/firewall/filter/delRule/' + uuid, {})
        print('DEL', desc, '->', r.status_code, r.text[:400])

# DNAT port yönlendirmesi
r = o.get('/api/firewall/d_nat/search_rule', params={'current': 1, 'rowCount': 200})
dn = r.json()
existing_dn = {row.get('descr', ''): row for row in dn.get('rows', [])}
print('dnat existing', list(existing_dn.keys()))
if 'WAN 8080 -> DMZ web 80' not in existing_dn:
    dnat = {
        'enabled': '1',
        'sequence': '10',
        'disabled': '0',
        'nordr': '0',
        'interface': 'wan',
        'ipprotocol': 'inet',
        'protocol': 'tcp',
        'source': {'network': 'any'},
        'destination': {'network': 'wanip', 'port': '8080'},
        'target': '192.168.20.10',
        'local-port': '80',
        'descr': 'WAN 8080 -> DMZ web 80',
        'log': '1',
    }
    r = o.post_json('/api/firewall/d_nat/add_rule', {'rule': dnat})
    print('ADD DNAT ->', r.status_code, r.text[:800])
else:
    print('SKIP dnat existing')

r = o.post_json('/api/firewall/alias/reconfigure', {})
print('alias reconfigure', r.status_code, r.text[:300])
r = o.post_json('/api/firewall/d_nat/apply', {})
print('dnat apply', r.status_code, r.text[:300])
r = o.post_json('/api/firewall/filter/apply', {})
print('filter apply', r.status_code, r.text[:500])
