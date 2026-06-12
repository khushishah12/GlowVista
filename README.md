# 🌟 Skin Analysis AI Web App

> **GlowVista** - An intelligent skin analysis platform powered by AI, providing comprehensive skin health insights and personalized recommendations.

![License](https://img.shields.io/badge/license-MIT-blue.svg)
![Version](https://img.shields.io/badge/version-1.0.0-green.svg)
![Status](https://img.shields.io/badge/status-Active%20Development-brightgreen.svg)

---

## 📋 Table of Contents

- [Project Overview](#project-overview)
- [Features](#features)
- [Tech Stack](#tech-stack)
- [Installation](#installation)
- [Usage](#usage)
- [API Documentation](#api-documentation)
- [Future Improvements](#future-improvements)
- [Contributing](#contributing)
- [License](#license)

---

## 🎯 Project Overview

**Skin Analysis AI Web App** is a full-stack web application that leverages artificial intelligence and computer vision to analyze skin conditions and provide actionable insights. The application combines a modern React-based frontend with a robust Node.js backend and a powerful Python ML pipeline for real-time skin analysis.

Whether you're interested in understanding acne severity, detecting dark circles, analyzing skin tone, or receiving personalized skincare recommendations, this platform provides comprehensive dermatological insights with an intuitive user interface.

---

## ✨ Features

### 🎬 Core Analysis Features
- **🔍 Face Detection** - Accurate facial region identification using MediaPipe
- **📊 Skin Scoring** - Comprehensive skin health assessment
- **🎨 Skin Tone Analysis** - Detailed skin tone classification and insights
- **🦠 Acne Detection & Estimation** - AI-powered acne severity assessment
- **👁️ Dark Circle Detection** - Identifies and analyzes under-eye concerns
- **📄 Automated Report Generation** - Professional skin analysis reports in PDF format

### 🎨 Frontend Features
- **Responsive Design** - Works seamlessly on desktop, tablet, and mobile devices
- **Interactive Dashboard** - Real-time visualization of analysis results
- **Data Charts & Graphs** - Beautiful charts powered by Recharts for result visualization
- **Smooth Animations** - Engaging UI transitions using Framer Motion
- **Image Upload & Preview** - User-friendly image handling and preview

### 🔐 Backend Features
- **JWT Authentication** - Secure user authentication and authorization
- **Rate Limiting** - Protection against abuse with configurable rate limits
- **Input Validation** - Comprehensive request validation
- **Security Headers** - Enhanced security with Helmet.js
- **File Upload Management** - Secure handling of image uploads
- **Database Integration** - MySQL persistence layer for user data and results

---

## 🛠️ Tech Stack

### **Frontend**
- ⚛️ **React 19** - Modern UI library with latest features
- 🎨 **Tailwind CSS** - Utility-first CSS framework for rapid styling
- 🚀 **Vite** - Lightning-fast build tool and dev server
- 📦 **Axios** - HTTP client for API communication
- ✨ **Framer Motion** - Advanced animation library
- 📈 **Recharts** - Composable charting library
- 🧭 **React Router** - Client-side routing

### **Backend**
- 🟢 **Node.js & Express.js** - Fast and scalable server framework
- 🔐 **JWT (jsonwebtoken)** - Token-based authentication
- 🔒 **bcryptjs** - Password hashing and security
- 📝 **Express Validator** - Request validation middleware
- 🛡️ **Helmet** - Security headers middleware
- 📤 **Multer** - File upload handling
- 📊 **MySQL2** - Database driver for MySQL
- 📝 **Morgan** - HTTP request logging

### **Machine Learning & Computer Vision**
- 🎬 **OpenCV** - Advanced image processing and analysis
- 🤖 **MediaPipe** - Google's ML framework for face detection and mesh analysis
- 🔢 **NumPy** - Numerical computations and array operations
- 📄 **ReportLab** - PDF generation for professional reports

### **Database**
- 🗄️ **MySQL** - Reliable relational database for persistent storage

---

## 📦 Installation

### Prerequisites
Before you begin, ensure you have the following installed:
- **Node.js** (v18 or higher)
- **Python** (v3.8 or higher)
- **MySQL Server** (v5.7 or higher)
- **npm** or **yarn** package manager
- **Git**

### Step 1: Clone the Repository
```bash
git clone https://github.com/khushishah12/GlowVista.git
cd GlowVista
```

### Step 2: Install Backend Dependencies
```bash
cd server
npm install
```

### Step 3: Install Frontend Dependencies
```bash
cd ../client
npm install
```

### Step 4: Install Python Dependencies
```bash
cd ../python
pip install -r requirements.txt
```

### Step 5: Configure Environment Variables

#### Backend (.env)
Create a `.env` file in the `server` directory:
```env
PORT=5000
DATABASE_HOST=localhost
DATABASE_USER=root
DATABASE_PASSWORD=your_password
DATABASE_NAME=skin_analysis
JWT_SECRET=your_secret_key_here
NODE_ENV=development
```

### Step 6: Initialize Database
```bash
cd server
npm run db:init
```

---

## 🚀 Usage

### Starting the Development Server

#### Terminal 1 - Backend Server
```bash
cd server
npm run dev
```
The backend will start on `http://localhost:5000`

#### Terminal 2 - Frontend Development Server
```bash
cd client
npm run dev
```
The frontend will typically start on `http://localhost:5173`

#### Terminal 3 - Python ML Pipeline (if needed for direct processing)
```bash
cd python
python pipeline.py
```

### Building for Production

#### Frontend Build
```bash
cd client
npm run build
```

#### Backend Production Run
```bash
cd server
npm start
```

### Using the Application

1. **Open Browser** - Navigate to `http://localhost:5173` (or the Vite dev server URL)
2. **Create Account** - Register with email and password
3. **Upload Image** - Click to upload a skin photo for analysis
4. **View Results** - Get instant AI-powered skin analysis results
5. **Download Report** - Export your analysis as a PDF report

### API Endpoints

**Base URL**: `http://localhost:5000/api`

#### Authentication
- `POST /auth/register` - Register new user
- `POST /auth/login` - User login
- `POST /auth/refresh` - Refresh JWT token

#### Analysis
- `POST /analyze/full` - Run comprehensive skin analysis
- `POST /analyze/acne` - Analyze acne severity
- `POST /analyze/dark-circles` - Detect dark circles
- `POST /analyze/skin-tone` - Analyze skin tone

#### User
- `GET /user/profile` - Get user profile
- `GET /user/history` - Get analysis history
- `DELETE /user/result/:id` - Delete analysis result

---

## 🔮 Future Improvements

### 🎯 Short Term (Next Release)
- [ ] **Real-time Video Analysis** - Live skin analysis through webcam feed
- [ ] **Advanced Filtering** - More sophisticated image preprocessing
- [ ] **Multi-language Support** - Internationalization (i18n) support
- [ ] **Dark Mode** - Dark theme for user interface
- [ ] **Mobile App** - React Native mobile applications (iOS & Android)

### 🌟 Medium Term
- [ ] **Personalized Skincare Recommendations** - AI-generated product recommendations
- [ ] **Before & After Tracking** - Compare skin improvements over time
- [ ] **Community Features** - Share results and connect with other users
- [ ] **Advanced Analytics** - Detailed trend analysis and insights
- [ ] **Integration with Skincare Brands** - Partner recommendations and reviews

### 🚀 Long Term
- [ ] **Augmented Reality (AR)** - AR-based virtual makeup and skincare trials
- [ ] **Telemedicine Integration** - Connect with dermatologists for consultations
- [ ] **Mobile Offline Support** - Offline analysis with cached ML models
- [ ] **Advanced ML Models** - Fine-tuned models for specific skin conditions
- [ ] **Insurance Integration** - Partnership with health insurance providers
- [ ] **Wearable Device Integration** - Support for skin analysis wearables

---

## 📖 Documentation

### Project Structure
```
GlowVista/
├── client/                 # React frontend application
│   ├── src/
│   ├── public/
│   ├── index.html
│   └── package.json
├── server/                 # Node.js/Express backend
│   ├── src/
│   │   ├── server.js
│   │   ├── routes/
│   │   ├── controllers/
│   │   └── db/
│   ├── uploads/           # User uploaded images
│   └── package.json
├── python/                # ML pipeline and analysis
│   ├── pipeline.py        # Main analysis pipeline
│   ├── face_detector.py
│   ├── skin_score.py
│   ├── acne_estimator.py
│   ├── dark_circle_detector.py
│   ├── skin_tone.py
│   ├── report_generator.py
│   ├── requirements.txt
│   └── test_*.py
└── README.md
```

---

## 🤝 Contributing

Contributions are welcome! Please follow these steps:

1. **Fork the Repository** - Create your own fork
2. **Create Feature Branch** - `git checkout -b feature/YourFeature`
3. **Make Changes** - Implement your improvements
4. **Write Tests** - Add tests for new features
5. **Commit Changes** - `git commit -m 'Add YourFeature'`
6. **Push to Branch** - `git push origin feature/YourFeature`
7. **Open Pull Request** - Submit a detailed PR description

---

## 🐛 Known Issues & Troubleshooting

### Common Issues

**MySQL Connection Error**
- Verify MySQL server is running
- Check database credentials in `.env` file
- Ensure database exists: `CREATE DATABASE skin_analysis;`

**Python Dependency Issues**
- Try: `pip install --upgrade pip setuptools wheel`
- Then reinstall requirements: `pip install -r requirements.txt`

**Port Already in Use**
- Change PORT in `.env` file
- Or kill the process using the port: `netstat -tuln | grep :5000`

---

## 📄 License

This project is licensed under the **MIT License** - see the [LICENSE](LICENSE) file for details.

---

## 👥 Authors

- **Khushi Shah** - Lead Developer


---

## 📞 Support & Contact

- **Issues** - Report bugs on [GitHub Issues](https://github.com/khushishah12/GlowVista/issues)
- **Email** - heyitskhushishah@gmail.com
- **Twitter** - [@khushi_codes](https://twitter.com)

---

## 🙏 Acknowledgments

- OpenCV and MediaPipe teams for powerful ML tools
- React and Vite communities for excellent frameworks
- All contributors and users for their support

---

<div align="center">

**⭐ If you find this project helpful, please consider giving it a star!**

Made with ❤️ by [Khushi Shah](https://github.com/khushishah12)

</div>

