import os
import re
import time
import requests
import urllib3

urllib3.disable_warnings()
# Lab ortami icin: OPN_URL, OPN_USER, OPN_PASS ortam degiskenleri (parola kodda tutulmaz)
BASE = os.environ.get('OPN_URL', 'https://192.168.10.1').rstrip('/')
USER = os.environ['OPN_USER']
PASS = os.environ['OPN_PASS']


class OPN:
    """OPNsense 26.7 REST API icin minimal istemci (oturum + CSRF)."""

    def __init__(self):
        self.s = requests.Session()
        self.s.headers.update({'Connection': 'close'})
        r = self.s.get(BASE + '/', verify=False, timeout=20)
        m = re.search(r'<input type="hidden" name="([^"]+)" value="([^"]+)"', r.text)
        data = {}
        if m:
            data[m.group(1)] = m.group(2)
        data.update({'usernamefld': USER, 'passwordfld': PASS, 'login': '1'})
        r = self.s.post(BASE + '/', data=data, verify=False, timeout=20, allow_redirects=True)
        if 'Dashboard' not in r.text:
            raise RuntimeError('login failed: ' + str(r.status_code))
        m = re.search(r'X-CSRFToken"\s*,\s*"([^"]+)"', r.text)
        self.csrf = m.group(1) if m else None
        if self.csrf:
            self.s.headers.update({'X-CSRFToken': self.csrf})

    def request(self, method, path, **kwargs):
        last = None
        for _ in range(4):
            try:
                return self.s.request(method, BASE + path, verify=False, timeout=30, **kwargs)
            except Exception as e:
                last = e
                time.sleep(1.5)
        raise last

    def get(self, path, **kwargs):
        return self.request('GET', path, **kwargs)

    def post_json(self, path, payload):
        return self.request('POST', path, json=payload, headers={'Content-Type': 'application/json'})

    def post_form(self, path, data):
        return self.request('POST', path, data=data)

    def post_empty(self, path):
        return self.request('POST', path)