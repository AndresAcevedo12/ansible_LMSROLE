#!/bin/bash
# Configure SSL Certificates for WebLogic CSS Domain
# Generates self-signed certificate and configures WebLogic to use it

set -e

DOMAIN_HOME="{{ domain_home }}"
DOMAIN_NAME="{{ domain_name }}"
JAVA_HOME="{{ java_home }}"
SECURITY_DIR="${DOMAIN_HOME}/security"
IDENTITY_KEYSTORE="${SECURITY_DIR}/identity.jks"
IDENTITY_KEYSTORE_PASS="{{ custom_keystore_password }}"
CUSTOM_TRUSTSTORE="/tmp/wlst-trust-{{ domain_name | lower | replace('_', '') }}.jks"
CUSTOM_TRUSTSTORE_PASS="{{ custom_truststore_password }}"
CERT_VALIDITY=3650  # 10 years

echo "========================================="
echo "WebLogic SSL Certificate Configuration"
echo "========================================="
echo ""
echo "Domain: $DOMAIN_NAME"
echo "Domain Home: $DOMAIN_HOME"
echo "Identity Keystore: $IDENTITY_KEYSTORE"
echo "Certificate Validity: $CERT_VALIDITY days (10 years)"
echo ""

# Create security directory if it doesn't exist
mkdir -p "$SECURITY_DIR"

# Generate self-signed certificate
echo "Step 1: Generating self-signed certificate..."
"$JAVA_HOME"/bin/keytool -genkeypair \
  -alias tomcat \
  -keyalg RSA \
  -keysize 2048 \
  -validity $CERT_VALIDITY \
  -keystore "$IDENTITY_KEYSTORE" \
  -storepass "$IDENTITY_KEYSTORE_PASS" \
  -keypass "$IDENTITY_KEYSTORE_PASS" \
  -dname "CN={{ ansible_fqdn }},O=SRS,C=US" \
  -ext SAN=DNS:{{ ansible_fqdn }},DNS:localhost,IP:127.0.0.1,IP:{{ nm_listen_address }} \
  2>/dev/null || echo "Certificate may already exist"

echo "✓ Self-signed certificate created"
echo ""

# Export certificate to PEM format
echo "Step 2: Exporting certificate to PEM format..."
"$JAVA_HOME"/bin/keytool -exportcert \
  -alias tomcat \
  -keystore "$IDENTITY_KEYSTORE" \
  -storepass "$IDENTITY_KEYSTORE_PASS" \
  -rfc \
  -file "$SECURITY_DIR/certificate.pem"

echo "✓ Certificate exported to PEM format"
echo ""

# Create trust keystore with the self-signed certificate
echo "Step 3: Creating trust keystore with self-signed certificate..."
rm -f "$CUSTOM_TRUSTSTORE"
"$JAVA_HOME"/bin/keytool -importcert \
  -noprompt \
  -alias {{ domain_name | lower }}_ca \
  -file "$SECURITY_DIR/certificate.pem" \
  -keystore "$CUSTOM_TRUSTSTORE" \
  -storepass "$CUSTOM_TRUSTSTORE_PASS" \
  -storetype JKS

echo "✓ Trust keystore created with certificate"
echo ""

# Display certificate details
echo "Step 4: Certificate Details"
echo "================================"
"$JAVA_HOME"/bin/keytool -list -v \
  -keystore "$IDENTITY_KEYSTORE" \
  -storepass "$IDENTITY_KEYSTORE_PASS" \
  -alias tomcat | grep -E "Owner:|Issuer:|Validity|Certificate fingerprints"

echo ""
echo "========================================="
echo "SSL Certificate Configuration Complete!"
echo "========================================="
echo ""
echo "Keystores created:"
echo "  Identity Keystore: $IDENTITY_KEYSTORE"
echo "  Trust Keystore: $CUSTOM_TRUSTSTORE"
echo ""
echo "Certificate Information:"
echo "  Alias: tomcat"
echo "  CN: {{ ansible_fqdn }}"
echo "  Validity: $CERT_VALIDITY days"
echo "  Key Algorithm: RSA (2048 bits)"
echo ""
echo "Next Steps:"
echo "1. WebLogic Domain configuration will be updated with SSL settings"
echo "2. AdminServer will use the identity keystore for SSL"
echo "3. Configure hostname verification in browsers (self-signed warning)"
echo ""
