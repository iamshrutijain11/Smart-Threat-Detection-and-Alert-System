import cv2
import requests
import time

def test_phone_cameras(phone_ip):
    """Test both front and back cameras on phone"""
    
    # Common endpoints for IP Webcam app
    endpoints = [
        {
            "name": "Back Camera (Main)",
            "url": f"http://{phone_ip}:8080/video",
            "description": "Primary back camera"
        },
        {
            "name": "Front Camera", 
            "url": f"http://{phone_ip}:8080/videofeed",
            "description": "Front-facing camera"
        },
        {
            "name": "Back Camera (Alt)",
            "url": f"http://{phone_ip}:8080/shot.jpg",
            "description": "Alternative back camera endpoint"
        },
        {
            "name": "Custom Port 8081",
            "url": f"http://{phone_ip}:8081/video", 
            "description": "Secondary port (if configured)"
        }
    ]
    
    working_cameras = []
    
    print(f"=== TESTING PHONE CAMERAS AT {phone_ip} ===\n")
    
    for endpoint in endpoints:
        print(f"Testing {endpoint['name']}...")
        print(f"URL: {endpoint['url']}")
        
        try:
            # Test HTTP connection
            if "shot.jpg" in endpoint['url']:
                # Still image endpoint
                response = requests.get(endpoint['url'], timeout=5)
                if response.status_code == 200 and len(response.content) > 1000:
                    print(f"✅ {endpoint['name']} - Still image available")
                    working_cameras.append(endpoint)
                else:
                    print(f"❌ {endpoint['name']} - No image data")
            else:
                # Video stream endpoint
                cap = cv2.VideoCapture(endpoint['url'], cv2.CAP_FFMPEG)
                cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
                time.sleep(1)
                
                ret, frame = cap.read()
                if ret and frame is not None:
                    print(f"✅ {endpoint['name']} - Video stream working!")
                    print(f"   Resolution: {frame.shape}")
                    working_cameras.append(endpoint)
                    cap.release()
                else:
                    print(f"❌ {endpoint['name']} - No video stream")
                    cap.release()
                    
        except Exception as e:
            print(f"❌ {endpoint['name']} - Error: {e}")
        
        print()
    
    return working_cameras

def generate_camera_config(phone_ip, working_cameras):
    """Generate camera configuration for multi-camera system"""
    
    config_code = f'''
# ================= MULTI-CAMERA CONFIGURATION =================
CAMERA_CONFIGS = ['''

    # Add working phone cameras
    for i, camera in enumerate(working_cameras):
        camera_type = "mobile_back" if "Back" in camera['name'] else "mobile_front"
        config_code += f'''
    {{
        "name": "{camera['name']}",
        "url": "{camera['url']}",
        "type": "{camera_type}"
    }},'''

    # Add standard cameras
    config_code += '''
    {
        "name": "Webcam",
        "url": 0,
        "type": "webcam"
    },
    {
        "name": "External USB Camera",
        "url": 1,
        "type": "usb"
    }
]'''

    return config_code

def main():
    print("=== PHONE CAMERA CONFIGURATION HELPER ===\n")
    
    print("Instructions for IP Webcam app:")
    print("1. Install 'IP Webcam' from Google Play Store")
    print("2. Open the app and go to 'Video preferences'")
    print("3. Set 'Camera' to 'Back camera' or 'Front camera'")
    print("4. Scroll down and tap 'Start server'")
    print("5. Note the IP address shown\n")
    
    phone_ip = input("Enter your phone's IP address: ").strip()
    
    if not phone_ip:
        print("❌ No IP address provided")
        return
    
    # Test cameras
    working_cameras = test_phone_cameras(phone_ip)
    
    if working_cameras:
        print(f"✅ Found {len(working_cameras)} working camera(s):")
        for i, camera in enumerate(working_cameras, 1):
            print(f"   {i}. {camera['name']} - {camera['description']}")
        
        print(f"\n📝 Camera configuration generated:")
        config = generate_camera_config(phone_ip, working_cameras)
        print(config)
        
        # Save to file
        with open("camera_config.txt", "w") as f:
            f.write(config)
        print(f"\n💾 Configuration saved to 'camera_config.txt'")
        
        print(f"\n🚀 To use multiple cameras:")
        print(f"   python multi_camera_detection.py")
        
    else:
        print("❌ No working cameras found")
        print("\nTroubleshooting:")
        print("1. Make sure IP Webcam app is running")
        print("2. Check WiFi connection")
        print("3. Try switching between front/back camera in app settings")
        print("4. Restart the IP Webcam server")

if __name__ == "__main__":
    main()