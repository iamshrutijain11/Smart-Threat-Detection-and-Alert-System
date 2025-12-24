import os
import socket
import ssl
import certifi
import sys
import traceback
from urllib.parse import urlparse

try:
    from database.db_connection import MONGO_URI
except Exception as e:
    print('Failed to import MONGO_URI:', e)
    sys.exit(1)

print('--- Environment proxy variables ---')
for k in ('HTTP_PROXY','http_proxy','HTTPS_PROXY','https_proxy','ALL_PROXY','all_proxy'):
    if os.environ.get(k):
        print(f'{k}={os.environ.get(k)}')

print('\n--- Parsed URI ---')
print(MONGO_URI)

# Resolve SRV if needed
hosts = []
if MONGO_URI.startswith('mongodb+srv://'):
    try:
        import dns.resolver
        # extract host after mongodb+srv://...@? could be with user
        without_prefix = MONGO_URI[len('mongodb+srv://'):]
        # remove userinfo if any
        if '@' in without_prefix:
            without_prefix = without_prefix.split('@',1)[1]
        # extract hostname until / or ?
        host = without_prefix.split('/')[0].split('?')[0]
        print('\nSRV host from URI:', host)
        answers = dns.resolver.resolve('_mongodb._tcp.' + host, 'SRV')
        for r in answers:
            h = str(r.target).rstrip('.')
            port = r.port
            hosts.append((h, port))
        print('Resolved SRV entries:')
        for h,p in hosts:
            print(' -', h, p)
    except Exception as e:
        print('SRV resolution failed:', type(e).__name__, e)
else:
    # extract host:port from mongodb:// url
    parsed = urlparse(MONGO_URI)
    netloc = parsed.netloc
    hosts = [(h.split(':')[0], int(h.split(':')[1]) if ':' in h else 27017) for h in netloc.split(',')]
    print('Direct hosts from URI:', hosts)

if not hosts:
    print('No hosts to test; aborting.')
    sys.exit(1)

print('\n--- Per-host connectivity and SSL tests ---')
for host,port in hosts:
    print(f'\nHost: {host}:{port}')
    try:
        ip = socket.gethostbyname(host)
        print('Resolved IP:', ip)
    except Exception as e:
        print('DNS resolve failed:', e)
        ip = None
    # TCP connect
    try:
        s = socket.create_connection((host, port), timeout=10)
        print('TCP connect: OK')
        s.close()
    except Exception as e:
        print('TCP connect failed:', type(e).__name__, e)
        continue

    # Attempt SSL handshake with default context (certifi)
    def try_ctx(ctx, label):
        try:
            s = socket.create_connection((host, port), timeout=10)
            ss = ctx.wrap_socket(s, server_hostname=host)
            print(f'{label}: handshake OK, cipher={ss.cipher()}, version={ss.version()}')
            ss.close()
            return True
        except Exception as e:
            print(f'{label}: handshake failed:', type(e).__name__, e)
            return False

    # Default
    ctx = ssl.create_default_context(cafile=certifi.where())
    try_ctx(ctx, 'default')

    # TLS 1.2
    try:
        ctx2 = ssl.SSLContext(ssl.PROTOCOL_TLSv1_2)
        ctx2.verify_mode = ssl.CERT_REQUIRED
        ctx2.load_verify_locations(cafile=certifi.where())
        try_ctx(ctx2, 'TLS1.2')
    except Exception as e:
        print('TLS1.2 context creation failed:', type(e).__name__, e)

    # TLS 1.3 (if supported via PROTOCOL_TLS_CLIENT or default)
    try:
        ctx3 = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
        ctx3.verify_mode = ssl.CERT_REQUIRED
        ctx3.load_verify_locations(cafile=certifi.where())
        try_ctx(ctx3, 'TLS_CLIENT')
    except Exception as e:
        print('TLS_CLIENT context creation failed:', type(e).__name__, e)

print('\n--- Attempting pymongo Client ping with debug options ---')
try:
    from pymongo import MongoClient
    import traceback
    # default
    try:
        c = MongoClient(MONGO_URI, tls=True, tlsCAFile=certifi.where(), serverSelectionTimeoutMS=10000)
        c.admin.command('ping')
        print('pymongo default: ping OK')
    except Exception as e:
        print('pymongo default: ping failed:', type(e).__name__, e)
        traceback.print_exc()

    # try allow invalid certs (not for prod)
    try:
        c2 = MongoClient(MONGO_URI, tls=True, tlsAllowInvalidCertificates=True, serverSelectionTimeoutMS=10000)
        c2.admin.command('ping')
        print('pymongo tlsAllowInvalidCertificates: ping OK')
    except Exception as e:
        print('pymongo tlsAllowInvalidCertificates: ping failed:', type(e).__name__, e)
        traceback.print_exc()

except Exception as e:
    print('pymongo tests could not be run:', e)

print('\n--- Diagnostics complete ---')
