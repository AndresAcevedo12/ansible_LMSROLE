#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
WLST Script to fix security realm and disable LDAP authentication
"""

import sys

# Configuration
domain_name = '{{ domain_name }}'
domain_home = '{{ domain_home }}'
oracle_home = '{{ oracle_home }}'
java_home = '{{ java_home }}'

print('===============================================')
print('Configuring Security Realm')
print('WebLogic Server 14.1.2.0')
print('Domain: ' + domain_name)
print('Domain Home: ' + domain_home)
print('===============================================')

try:
    # Read domain in offline mode
    print('\nReading domain configuration...')
    readDomain(domain_home)
    
    # Navigate to realm
    realm_path = '/SecurityConfiguration/' + domain_name + '/Realms/myrealm'
    cd(realm_path)
    realm = cmo
    
    print('Current realm: myrealm')
    
    # Get authentication providers
    print('\nProcessing authentication providers...')
    providers = list(realm.getAuthenticationProviders() or [])
    
    print('Auth providers (current order):')
    for p in providers:
        try:
            clazz = p.getProviderClassName() or ''
        except:
            clazz = ''
        print(' - %s | %s' % (p.getName(), clazz))
    
    # Identify providers to remove (keep only defaults)
    allowed = ['DefaultAuthenticator', 'DefaultIdentityAsserter']
    to_delete = []
    for p in providers:
        name = p.getName()
        if name not in allowed:
            to_delete.append(name)
    
    # Delete non-default providers
    if to_delete:
        cd(realm_path + '/AuthenticationProviders')
        for name in to_delete:
            print('Deleting authentication provider: ' + name)
            delete(name, 'AuthenticationProvider')
        print('Removed ' + str(len(to_delete)) + ' provider(s): ' + ', '.join(to_delete))
    else:
        print('No non-default providers found to delete.')
    
    # Ensure DefaultAuthenticator exists + REQUIRED
    print('\nConfiguring DefaultAuthenticator...')
    cd(realm_path + '/AuthenticationProviders')
    try:
        cd('DefaultAuthenticator')
        print('DefaultAuthenticator found')
    except:
        print('Creating DefaultAuthenticator')
        cd(realm_path)
        create('DefaultAuthenticator', 'AuthenticationProvider')
        cd(realm_path + '/AuthenticationProviders/DefaultAuthenticator')
        set('ProviderClassName', 'weblogic.security.providers.authentication.DefaultAuthenticator')
    
    cd(realm_path + '/AuthenticationProviders/DefaultAuthenticator')
    set('ControlFlag', 'REQUIRED')
    print('DefaultAuthenticator set as REQUIRED')
    
    # Fix Node Manager type to SSL (CSS uses SSL)
    print('\nConfiguring Node Manager type...')
    cd('/')
    machines = cmo.getMachines() or []
    for m in machines:
        mname = m.getName()
        try:
            cd('/Machines/%s' % mname)
            nm = cmo.getNodeManager()
            if nm:
                set('NMType', 'Plain')
                print('Set NMType=Plain for machine: ' + mname)
        except:
            print('Note: Could not configure NodeManager for machine: ' + mname)
    
    # Save domain
    print('\nSaving domain configuration...')
    cd('/')
    updateDomain()
    closeDomain()
    
    print('\n===============================================')
    print('Security realm configuration completed!')
    print('LDAP authentication has been disabled.')
    print('DefaultAuthenticator is now the primary auth provider.')
    print('Node Manager type set to Plain.')
    print('===============================================')
    
except Exception as e:
    print('ERROR: ' + str(e))
    dumpStack()
    sys.exit(1)

sys.exit(0)
