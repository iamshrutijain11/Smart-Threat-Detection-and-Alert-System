import cv2
import requests
import socket
import time

def get_local_ip():
    """Get your computer's local IP address"""
    try:
        # Connect to a remote server to get local IP
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        local_ip = s.getsockname()[0]
        s.close()
        return local_ip
    except:
        return "Unable to get IP"

def test_phone_camera(ip_address, port=8080):
    """Test connection to phone camera"""
    url = f"http://{ip_address}:{port}/video"
    
    print(f"Testing connection to: {url}")
    
    try:
        # Test HTTP connection first
        response = requests.get(f"http://{ip_address}:{port}", timeout=5)
        print(f"✅ HTTP connection successful: {response.status_code}")
        
        # Test video stream
        cap = cv2.VideoCapture(url, cv2.CAP_FFMPEG)
        cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
        
        ret, frame = cap.read()
        if ret and frame is not None:
            print("✅ Video stream working!")
            print(f"Frame size: {frame.shape}")
            cap.release()
            return True
        else:
            print("❌ Video stream failed")
            cap.release()
            return False
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Connection failed: {e}")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def scan_network_for_cameras():
    """Scan local network for IP cameras"""
    local_ip = get_local_ip()
    if local_ip == "Unable to get IP":
        print("❌ Cannot determine local IP")
        return
    
    print(f"Your computer's IP: {local_ip}")
    
    # Get network base (e.g., 192.168.1.x)
    ip_parts = local_ip.split('.')
    network_base = '.'.join(ip_parts[:3])
    
    print(f"Scanning network {network_base}.x for cameras...")
    
    found_cameras = []
    
    # Scan common IP range
    for i in range(100, 200):  # Common range for mobile devices
        ip = f"{network_base}.{i}"
        if ip == local_ip:
            continue
            
        try:
            # Quick test for port 8080
            response = requests.get(f"http://{ip}:8080", timeout=1)
            if response.status_code == 200:
                print(f"✅ Found potential camera at: {ip}:8080")
                found_cameras.append(ip)
        except:
            pass
    
    return found_cameras

if __name__ == "__main__":
    print("=== PHONE CAMERA SETUP HELPER ===\n")
    
    print("1. First, install an IP camera app on your phone:")
    print("   - Android: 'IP Webcam' (recommended)")
    print("   - iPhone: 'EpocCam' or 'iVCam'")
    print()
    
    print("2. Make sure your phone and computer are on the same WiFi network")
    print()
    
    # Show local IP
    local_ip = get_local_ip()
    print(f"Your computer's IP: {local_ip}")
    print()
    
    # Option to test specific IP
    print("3. Enter your phone's IP address (or press Enter to scan network):")
    phone_ip = input("Phone IP: ").strip()
    
    if phone_ip:
        # Test specific IP
        if test_phone_camera(phone_ip):
            print(f"\n✅ SUCCESS! Use this IP in threat_detection.py:")
            print(f'MOBILE_IP = "http://{phone_ip}:8080"')
        else:
            print(f"\n❌ Failed to connect to {phone_ip}")
    else:
        # Scan network
        print("\nScanning network for cameras...")
        found_cameras = scan_network_for_cameras()
        
        if found_cameras:
            print(f"\n✅ Found {len(found_cameras)} potential camera(s):")
            for ip in found_cameras:
                print(f"   http://{ip}:8080")
                
            print(f"\nTest each IP and update threat_detection.py with:")
            for ip in found_cameras:
                print(f'MOBILE_IP = "http://{ip}:8080"')
        else:
            print("\n❌ No cameras found on network")
            print("\nTroubleshooting:")
            print("1. Make sure your phone camera app is running")
            print("2. Check that both devices are on same WiFi")
            print("3. Try manually entering your phone's IP")