"""KalkanFW kural setinde kullanılan OPNsense port alias'larını oluşturur."""
from opn import OPN

ALIASES = [
    {'enabled': '1', 'name': 'WEB_PORTS', 'type': 'port', 'content': '80,443',
     'description': 'TCP 80/443 (web)'},
    {'enabled': '1', 'name': 'DNS_NTP_PORTS', 'type': 'port', 'content': '53,123',
     'description': 'UDP 53/123 (DNS, NTP)'},
    {'enabled': '1', 'name': 'DMZ_APP_PORTS', 'type': 'port', 'content': '80,443,5201',
     'description': 'DMZ TCP 80/443/5201 (web, iperf3)'},
]


def main():
    client = OPN()
    for alias in ALIASES:
        response = client.post_json('/api/firewall/alias/addItem', {'alias': alias})
        print(alias['name'], response.status_code, response.text[:500])
    response = client.post_json('/api/firewall/alias/reconfigure', {})
    print('reconfigure', response.status_code, response.text[:500])
    response = client.get('/api/firewall/alias/searchItem',
                          params={'current': 1, 'rowCount': 100})
    print('search', response.status_code, response.text[:1000])


if __name__ == '__main__':
    main()
