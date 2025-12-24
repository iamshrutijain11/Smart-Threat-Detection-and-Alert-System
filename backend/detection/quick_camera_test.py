import cv2
import requests

def quick_test(ip):
    """Quick test for phone camera"""
    url = f"http://{ip}:8080"
    
    try:
        print(f"Testing: {url}")
        response = requests.get(url, timeout=3)
        print(f"✅ Connection successful: {response.status_code}")
        
        # Test video stream
        cap = cv2.VideoCapture(f"{url}/video")
        ret, frame = cap.read()
        if ret:
            print(f"✅ Video working! Frame size: {frame.shape}")
            cap.release()
            return True
        else:
            print("❌ Video stream failed")
            cap.release()
            return False
    except Exception as e:
        print(f"❌ Failed: {e}")
        return False

if __name__ == "__main__":
    print("=== QUICK CAMERA TEST ===")
    print("Enter your phone's IP (from the camera app):")
    ip = input("IP: ").strip()
    
    if ip:
        if quick_test(ip):
            print(f"\n✅ SUCCESS! Update threat_detection.py with:")
            print(f'MOBILE_IP = "http://{ip}:8080"')
        else:
            print("\n❌ Connection failed")
            print("Make sure:")
            print("1. Camera app is running on phone")
            print("2. Both devices on same WiFi")
            print("3. IP address is correct")