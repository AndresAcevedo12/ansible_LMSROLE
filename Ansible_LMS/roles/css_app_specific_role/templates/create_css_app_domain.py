#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
WLST Script to create CSS App WLS Domain
Fusion Middleware Configuration Wizard - WebLogic Server 14.1.2.0
"""

import os
import sys

# Domain configuration
domain_name = '{{ domain_name }}'
domain_home = '{{ domain_home }}'
oracle_home = '{{ oracle_home }}'
java_home = '{{ java_home }}'

# Admin Server configuration
admin_server_name = '{{ admin_server_name }}'
admin_server_address = '{{ admin_server_address }}'
admin_listen_port = {{ admin_listen_port }}
admin_ssl_listen_port = {{ admin_ssl_listen_port }}
admin_username = '{{ admin_username }}'
admin_password = '{{ admin_password }}'

# Domain mode
domain_mode = '{{ domain_mode }}'

# Listen port configuration
enable_listen_port = {{ 'true' if enable_listen_port else 'false' }}
listen_port = {{ listen_port }}
enable_ssl_listen_port = {{ 'true' if enable_ssl_listen_port else 'false' }}
ssl_listen_port = {{ ssl_listen_port }}

# Node Manager configuration
nm_listen_port = {{ nm_listen_port }}
nm_listen_address = '{{ nm_listen_address }}'
enable_nodemanager_auth = {{ 'true' if enable_nodemanager_auth else 'false' }}
nm_connection_type = '{{ nm_connection_type }}'

print('===============================================')
print('Creating CSS App WLS Domain')
print('WebLogic Server 14.1.2.0')
print('Domain: ' + domain_name)
print('Domain Home: ' + domain_home)
print('Domain Mode: ' + domain_mode)
print('===============================================')

# Read WebLogic base template
print('\nReading WebLogic base template...')
readTemplate(oracle_home + '/wlserver/common/templates/wls/wls.jar')

# Set admin user password
print('\nSetting admin user password...')
cd('/Security/base_domain/User/weblogic')
cmo.setPassword(admin_password)
cd('/')

# Configure domain settings
print('\nConfiguring domain settings...')
setOption('DomainName', domain_name)
setOption('JavaHome', java_home)

# Configure Admin Server
print('\nConfiguring Admin Server...')
cd('/')
cd('Servers/AdminServer')
set('Name', admin_server_name)
set('ListenAddress', admin_server_address)
set('ListenPort', admin_listen_port)

# Create and configure SSL for Admin Server if enabled
if enable_ssl_listen_port:
    print('Configuring Admin Server SSL...')
    try:
        cd('/Servers/AdminServer/SSL/AdminServer')
        set('Enabled', 'true')
        set('ListenPort', admin_ssl_listen_port)
    except:
        print('Creating SSL configuration...')
        cd('/')
        cd('Servers/AdminServer')
        create('AdminServer', 'SSL')
        cd('/Servers/AdminServer/SSL/AdminServer')
        set('Enabled', 'true')
        set('ListenPort', admin_ssl_listen_port)

# Configure Node Manager settings
print('\nConfiguring Node Manager settings...')
cd('/')
cd('NMProperties')
set('ListenAddress', nm_listen_address)
set('ListenPort', nm_listen_port)
set('SecureListener', 'true')
set('AuthenticationEnabled', 'false')
set('NodeManagerHome', domain_home + '/nodemanager')
print('Node Manager configured with listen address: ' + nm_listen_address + ' and port: ' + str(nm_listen_port))

# Configure Node Manager username and password in security realm
print('\nConfiguring Node Manager username and password...')
cd('/')
try:
    cd('SecurityConfiguration/' + domain_name)
    set('NodeManagerUsername', '{{ admin_username }}')
    set('NodeManagerPasswordEncrypted', '{{ admin_password }}')
    print('Node Manager credentials configured successfully')
except:
    print('Note: Node Manager credentials will be configured via nodemanager.properties')

# Configure Machine/Node Manager Topology (Page 11)
print('\nConfiguring Machine and Node Manager topology...')
cd('/')
try:
    create('Machine_CSS_14C', 'Machine')
    cd('Machine/Machine_CSS_14C')
    create('LocalMachine', 'NodeManager')
    cd('NodeManager/LocalMachine')
    set('ListenAddress', nm_listen_address)
    set('ListenPort', nm_listen_port)
    if nm_connection_type.lower() == 'ssl':
        set('NMType', 'SSL')
    else:
        set('NMType', 'Plain')
    print('Machine/NodeManager configured with connection type: ' + nm_connection_type)
except:
    print('Machine/NodeManager topology already exists')

# Configure Managed Servers (Page 8) - 7 CSS servers
print('\nConfiguring Managed Servers (7 CSS servers)...')
cd('/')
try:
    # Create managed server 1 - csslao001_14c (Chile)
    create('csslao001_14c', 'Server')
    cd('/Servers/csslao001_14c')
    set('ListenAddress', admin_server_address)
    set('ListenPort', 7050)
    set('AdministrationPort', 9003)
    create('csslao001_14c', 'SSL')
    cd('/Servers/csslao001_14c/SSL/csslao001_14c')
    set('Enabled', 'true')
    set('ListenPort', 15012)
    
    # Create managed server 2 - csslao002_14c (Columbia)
    cd('/')
    create('csslao002_14c', 'Server')
    cd('/Servers/csslao002_14c')
    set('ListenAddress', admin_server_address)
    set('ListenPort', 7052)
    set('AdministrationPort', 9004)
    create('csslao002_14c', 'SSL')
    cd('/Servers/csslao002_14c/SSL/csslao002_14c')
    set('Enabled', 'true')
    set('ListenPort', 15022)
    
    # Create managed server 3 - csslao003_14c (Brazil)
    cd('/')
    create('csslao003_14c', 'Server')
    cd('/Servers/csslao003_14c')
    set('ListenAddress', admin_server_address)
    set('ListenPort', 7054)
    set('AdministrationPort', 9005)
    create('csslao003_14c', 'SSL')
    cd('/Servers/csslao003_14c/SSL/csslao003_14c')
    set('Enabled', 'true')
    set('ListenPort', 15032)
    
    # Create managed server 4 - csslao004_14c (Mexico)
    cd('/')
    create('csslao004_14c', 'Server')
    cd('/Servers/csslao004_14c')
    set('ListenAddress', admin_server_address)
    set('ListenPort', 7056)
    set('AdministrationPort', 9006)
    create('csslao004_14c', 'SSL')
    cd('/Servers/csslao004_14c/SSL/csslao004_14c')
    set('Enabled', 'true')
    set('ListenPort', 15042)
    
    # Create managed server 5 - cssclco005_14c (LAO Web Services)
    cd('/')
    create('cssclco005_14c', 'Server')
    cd('/Servers/cssclco005_14c')
    set('ListenAddress', admin_server_address)
    set('ListenPort', 7058)
    set('AdministrationPort', 9007)
    create('cssclco005_14c', 'SSL')
    cd('/Servers/cssclco005_14c/SSL/cssclco005_14c')
    set('Enabled', 'true')
    set('ListenPort', 15052)
    
    # Create managed server 6 - csslao006_14c (LAO Web Services)
    cd('/')
    create('csslao006_14c', 'Server')
    cd('/Servers/csslao006_14c')
    set('ListenAddress', admin_server_address)
    set('ListenPort', 15061)
    set('AdministrationPort', 9008)
    create('csslao006_14c', 'SSL')
    cd('/Servers/csslao006_14c/SSL/csslao006_14c')
    set('Enabled', 'true')
    set('ListenPort', 15062)
    
    # Create managed server 7 - csslao007_14c (LAO Web Services)
    cd('/')
    create('csslao007_14c', 'Server')
    cd('/Servers/csslao007_14c')
    set('ListenAddress', admin_server_address)
    set('ListenPort', 15071)
    set('AdministrationPort', 9009)
    create('csslao007_14c', 'SSL')
    cd('/Servers/csslao007_14c/SSL/csslao007_14c')
    set('Enabled', 'true')
    set('ListenPort', 15072)
    
except Exception as e:
    print('Error configuring managed servers: ' + str(e))
    dumpStack()

# Assign Servers to Machines (Page 12)
print('\nAssigning servers to machines...')
cd('/')
try:
    cd('Servers/AdminServer')
    set('Machine', 'Machine_CSS_14C')
    
    cd('/')
    cd('Servers/csslao001_14c')
    set('Machine', 'Machine_CSS_14C')
    
    cd('/')
    cd('Servers/csslao002_14c')
    set('Machine', 'Machine_CSS_14C')
    
    cd('/')
    cd('Servers/csslao003_14c')
    set('Machine', 'Machine_CSS_14C')
    
    cd('/')
    cd('Servers/csslao004_14c')
    set('Machine', 'Machine_CSS_14C')
    
    cd('/')
    cd('Servers/cssclco005_14c')
    set('Machine', 'Machine_CSS_14C')
    
    cd('/')
    cd('Servers/csslao006_14c')
    set('Machine', 'Machine_CSS_14C')
    
    cd('/')
    cd('Servers/csslao007_14c')
    set('Machine', 'Machine_CSS_14C')
except:
    print('Server to machine assignment error')

# Set domain mode to production
print('\nSetting domain mode to production...')
cd('/')
set('ProductionModeEnabled', 'true')
set('AdministrationPortEnabled', 'false')

# Write domain
print('\nWriting domain to: ' + domain_home)
writeDomain(domain_home)
closeTemplate()

print('\n===============================================')
print('CSS App WLS Domain created successfully!')
print('Domain Name: ' + domain_name)
print('Domain Home: ' + domain_home)
print('Admin Server: ' + admin_server_name)
print('Admin Server Address: ' + admin_server_address)
print('Admin Listen Port: ' + str(admin_listen_port))
print('Admin SSL Listen Port: ' + str(admin_ssl_listen_port))
print('Domain Mode: ' + domain_mode)
print('Node Manager Port: ' + str(nm_listen_port))
print('Admin Username: ' + admin_username)
print('Machine: Machine_CSS_14C')
print('Managed Servers: 7 (csslao001-004, cssclco005-007)')
print('Managed Server Admin Ports: 9003-9009')
print('===============================================')

exit()
