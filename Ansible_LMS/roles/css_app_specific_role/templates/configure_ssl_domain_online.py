#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
WLST Script (online) to configure SSL certificates for WebLogic domain
"""

import sys

# Configuration
domain_name = '{{ domain_name }}'
admin_user = '{{ admin_username }}'
admin_pass = '{{ admin_password }}'
admin_url = 't3://{{ admin_server_address if admin_server_address != "0.0.0.0" else "localhost" }}:{{ admin_listen_port }}'
identity_keystore = '{{ domain_home }}/security/identity.jks'
identity_keystore_password = '{{ custom_keystore_password }}'
trust_keystore = '{{ custom_truststore_path }}'
trust_keystore_password = '{{ custom_truststore_password }}'

print('===============================================')
print('Configuring SSL Certificates for WebLogic (Online)')
print('===============================================')
print('Domain: ' + domain_name)
print('Admin URL: ' + admin_url)

try:
    print('\nConnecting to AdminServer...')
    connect(admin_user, admin_pass, admin_url)

    print('\nStarting edit session...')
    edit()
    startEdit()

    # Configure keystores on Server MBean
    print('\nConfiguring server keystores...')
    cd('/Servers/AdminServer')
    cmo.setKeyStores('CustomIdentityAndCustomTrust')
    cmo.setCustomIdentityKeyStoreFileName(identity_keystore)
    cmo.setCustomIdentityKeyStoreType('JKS')
    cmo.setCustomIdentityKeyStorePassPhrase(identity_keystore_password)
    cmo.setCustomTrustKeyStoreFileName(trust_keystore)
    cmo.setCustomTrustKeyStoreType('JKS')
    cmo.setCustomTrustKeyStorePassPhrase(trust_keystore_password)
    print('  ✓ Server keystores configured')

    # Configure SSL MBean
    print('\nConfiguring SSL settings...')
    cd('/Servers/AdminServer/SSL/AdminServer')
    cmo.setEnabled(True)
    cmo.setListenPort(int('{{ admin_ssl_listen_port }}'))
    cmo.setServerPrivateKeyAlias('tomcat')
    cmo.setServerPrivateKeyPassPhrase(identity_keystore_password)
    print('  ✓ SSL settings configured')

    # Enable/disable HTTP listen port based on configuration
    print('\nConfiguring HTTP listen port...')
    cd('/Servers/AdminServer')
    cmo.setListenPortEnabled({{ enable_listen_port | lower }})

    print('\nSaving changes...')
    save()
    activate(block='true')

    print('\n===============================================')
    print('SSL Configuration Completed Successfully!')
    print('===============================================')

    disconnect()
    exit()

except Exception as e:
    print('ERROR: ' + str(e))
    dumpStack()
    try:
        cancelEdit('y')
    except:
        pass
    sys.exit(1)

sys.exit(0)
