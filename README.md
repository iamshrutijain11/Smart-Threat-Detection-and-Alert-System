# 🛡️ Smart Threat Detection System

An AI-powered real-time threat detection system using YOLO object detection with React frontend and FastAPI backend. Features live video streaming, phone camera integration, and advanced threat analysis.

## ✨ Features

### 🔍 **AI Detection Capabilities**
- **Real-time Object Detection** using YOLO models
- **Weapon Detection** (knives, scissors) with critical alerts
- **Unattended Bag Monitoring** with time-based threat escalation
- **Person Tracking** and movement analysis
- **Hand Gesture Recognition** mode
- **Phone Camera Integration** for remote monitoring

### 📱 **Frontend Features**
- **Live Video Streaming** with WebSocket integration
- **Interactive Dashboard** with real-time statistics
- **Threat Analysis** page for image uploads
- **Incident History** management
- **Model Configuration** and switching
- **Responsive Design** for mobile and desktop

### 🚀 **Backend Features**
- **FastAPI** REST API with automatic documentation
- **WebSocket** real-time communication
- **Multiple Camera Support** (webcam + mobile)
- **Hot-swappable Models** for different detection needs
- **Comprehensive Logging** and error handling

## 🏗️ Architecture

```
Smart Threat Detection System/
├── 📱 Frontend (React)          # User interface
├── 🔧 Backend (FastAPI)         # API server
├── 🤖 Engine (YOLO)            # AI detection engine
├── 📊 Models                    # YOLO model files
└── 💾 Database                  # Incident storage
```

## 🛠️ Installation

### Prerequisites
- **Python 3.8+**
- **Node.js 16+**
- **Git**

### 1. Clone Repository
```bash
git clone https://github.com/yourusername/smart-threat-detection.git
cd smart-threat-detection
```

### 2. Backend Setup
```bash
cd backend
pip install -r requirements.txt
```

### 3. Frontend Setup
```bash
cd frontend
npm install
```

### 4. Download YOLO Models
Place your YOLO model files (`.pt`) in the `models/` directory:
- `models/yolov8n.pt` (nano - fastest)
- `models/yolov8m.pt` (medium - balanced)

## 🚀 Quick Start

### Option 1: Run Everything (Windows)
```bash
start_system.bat
```

### Option 2: Manual Start
```bash
# Terminal 1 - Backend
cd backend
python -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload

# Terminal 2 - Frontend
cd frontend
npm start
```

### Option 3: Individual Components
```bash
# Backend only
start_backend.bat

# Frontend only
start_frontend.bat
```

## 📱 Phone Camera Setup

### For Android:
1. Install **"IP Webcam"** from Google Play Store
2. Open the app and tap **"Start Server"**
3. Note the IP address (e.g., `http://192.168.1.45:8080`)
4. Update the IP in your system or use environment variable:
   ```bash
   set MOBILE_CAMERA_IP=http://192.168.1.45:8080
   ```

### For iPhone:
1. Install **"EpocCam"** from App Store
2. Follow the app's setup instructions
3. Configure the IP address in the system

## 🌐 Access Points

- **Frontend Dashboard**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs
- **WebSocket Endpoint**: ws://localhost:8000/ws

## 📊 API Endpoints

### Detection Control
- `POST /start` - Start threat detection
- `POST /stop` - Stop threat detection
- `POST /switch-mode` - Toggle between threat/gesture modes
- `GET /status` - Get system status

### Model Management
- `GET /model` - Get current model info
- `POST /model/switch` - Switch YOLO model
- `GET /model/list` - List available models

### Analysis
- `POST /infer` - Analyze uploaded image
- `GET /frame` - Get current frame data

## 🎯 Usage Examples

### 1. Live Threat Detection
1. Open the dashboard at http://localhost:3000
2. Click **"Start Stream"** to begin live detection
3. Point camera at objects to see real-time analysis
4. Monitor threat levels and alerts

### 2. Image Analysis
1. Go to **"Threat Analysis"** page
2. Upload an image file
3. Adjust confidence and IoU thresholds
4. Click **"Analyze Image"** for results

### 3. Mode Switching
- **Threat Detection Mode**: Detects weapons, bags, persons
- **Hand Gesture Mode**: Recognizes hand gestures and poses

## ⚙️ Configuration

### Environment Variables
```bash
# Backend
BACKEND_MODEL_PATH=models/yolov8n.pt
MOBILE_CAMERA_IP=http://192.168.1.45:8080

# Frontend
REACT_APP_API_URL=http://localhost:8000
```

### Detection Thresholds
```python
# In backend/detection/threat_detector_service.py
CONF = 0.45          # Confidence threshold
IOU = 0.5            # IoU threshold
PROXIMITY_THRESHOLD = 150  # Pixels for bag attendance
```

## 🔧 Development

### Backend Development
```bash
cd backend
python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### Frontend Development
```bash
cd frontend
npm start
```

### Adding New Detection Classes
1. Update `WEAPON_CLASSES` or `BAG_CLASSES` in `threat_detector_service.py`
2. Modify color schemes in the configuration
3. Update frontend detection icons and labels

## 📁 Project Structure

```
smart-threat-detection/
├── 📱 frontend/
│   ├── src/
│   │   ├── components/          # React components
│   │   ├── pages/              # Main pages
│   │   └── App.jsx             # Main app component
│   └── package.json
├── 🔧 backend/
│   ├── detection/              # AI detection modules
│   ├── routes.py              # API routes
│   ├── main.py                # FastAPI app
│   └── websocket.py           # WebSocket handler
├── 🤖 engine/
│   ├── threat_engine.py       # Main detection engine
│   └── gesture_engine.py      # Gesture recognition
├── 📊 models/                 # YOLO model files
├── 💾 saved_frames/           # Detection results
└── 📋 README.md
```

## 🐛 Troubleshooting

### Common Issues

**1. Camera Not Connecting**
- Check if IP camera app is running on phone
- Verify both devices are on same WiFi network
- Try updating the mobile IP address

**2. Model Loading Errors**
- Ensure YOLO model files are in `models/` directory
- Check file permissions and paths
- Verify model compatibility with ultralytics

**3. WebSocket Connection Failed**
- Check if backend server is running on port 8000
- Verify firewall settings
- Try refreshing the frontend page

**4. Detection Not Working**
- Verify camera permissions
- Check lighting conditions
- Adjust confidence thresholds

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **Ultralytics YOLO** for the object detection models
- **FastAPI** for the high-performance backend framework
- **React** for the modern frontend framework
- **OpenCV** for computer vision capabilities

## 📞 Support

For support and questions:
- Create an issue on GitHub
- Check the [API documentation](http://localhost:8000/docs)
- Review the troubleshooting section

---

**Built with ❤️ for enhanced security and safety**