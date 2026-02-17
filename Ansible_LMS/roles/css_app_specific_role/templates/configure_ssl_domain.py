#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
WLST Script to configure SSL certificates for WebLogic domain
"""

import sys

# Configuration
domain_name = '{{ domain_name }}'
domain_home = '{{ domain_home }}'
oracle_home = '{{ oracle_home }}'
java_home = '{{ java_home }}'
identity_keystore = '{{ domain_home }}/security/identity.jks'
identity_keystore_password = '{{ custom_keystore_password }}'
trust_keystore = '/tmp/wlst-trust-{{ domain_name | lower | replace('_', '') }}.jks'
trust_keystore_password = '{{ custom_truststore_password }}'

print('===============================================')
print('Configuring SSL Certificates for WebLogic')
print('===============================================')
print('Domain: ' + domain_name)
print('Domain Home: ' + domain_home)

try:
    # Read domain in offline mode
    print('\nReading domain configuration...')
    readDomain(domain_home)
    cd('/')
    
    # Configure identity and trust keystores (Server MBean)
    print('\nConfiguring identity/trust keystores (server)...')
    cd('/Servers/AdminServer')
    set('KeyStores', 'CustomIdentityAndCustomTrust')
    set('CustomIdentityKeyStoreFileName', identity_keystore)
    set('CustomIdentityKeyStoreType', 'JKS')
    set('CustomIdentityKeyStorePassPhrase', identity_keystore_password)
    set('CustomIdentityKeyStorePassPhraseEncrypted', identity_keystore_password)
    set('CustomTrustKeyStoreFileName', trust_keystore)
    set('CustomTrustKeyStoreType', 'JKS')
    set('CustomTrustKeyStorePassPhrase', trust_keystore_password)
    set('CustomTrustKeyStorePassPhraseEncrypted', trust_keystore_password)
    print('  ✓ Server keystores configured')
    
    # Configure listening ports
    print('\nConfiguring listening ports...')
    cd('/Servers/AdminServer')
    cmo.setListenPort(int('{{ admin_listen_port }}'))
    print('  HTTP Port: {{ admin_listen_port }}')
    print('  HTTPS Port: {{ admin_ssl_listen_port }}')
    
    # Disable HTTP if needed (keep disabled for security)
    cmo.setListenPortEnabled({{ enable_listen_port | lower }})
    
    # Configure SSL listen port and private key on SSL MBean
    cd('/Servers/AdminServer/SSL/AdminServer')
    cmo.setListenPort(int('{{ admin_ssl_listen_port }}'))
    cmo.setEnabled(True)
    set('ServerPrivateKeyAlias', 'tomcat')
    set('ServerPrivateKeyPassPhrase', identity_keystore_password)
    set('ServerPrivateKeyPassPhraseEncrypted', identity_keystore_password)
    
    # Save domain
    print('\nSaving domain configuration...')
    cd('/')
    updateDomain()
    closeDomain()
    
    print('\n===============================================')
    print('SSL Configuration Completed Successfully!')
    print('===============================================')
    print('Identity Keystore: ' + identity_keystore)
    print('Trust Keystore: ' + trust_keystore)
    print('AdminServer HTTPS Port: {{ admin_ssl_listen_port }}')
    print('')
    print('Note: The certificate is self-signed.')
    print('Your browser will show a security warning.')
    print('To avoid this, import the certificate into your')
    print('browser or accept the security exception.')
    print('===============================================')
    
except Exception as e:
    print('ERROR: ' + str(e))
    dumpStack()
    sys.exit(1)

sys.exit(0)
