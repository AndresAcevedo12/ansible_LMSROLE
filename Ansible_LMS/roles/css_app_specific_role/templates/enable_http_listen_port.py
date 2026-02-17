#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
WLST Script (offline) to temporarily enable AdminServer HTTP listen port
"""

import sys

domain_name = '{{ domain_name }}'
domain_home = '{{ domain_home }}'
admin_listen_port = {{ admin_listen_port }}

print('===============================================')
print('Enabling AdminServer HTTP Listen Port (Temporary)')
print('Domain: ' + domain_name)
print('Domain Home: ' + domain_home)
print('===============================================')

try:
    readDomain(domain_home)
    cd('/Servers/AdminServer')
    set('ListenPort', admin_listen_port)
    set('ListenPortEnabled', 'true')
    updateDomain()
    closeDomain()
    print('HTTP listen port enabled on ' + str(admin_listen_port))
except Exception as e:
    print('ERROR: ' + str(e))
    dumpStack()
    sys.exit(1)

sys.exit(0)
