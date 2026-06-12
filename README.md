# SkinAnalysis — AI-Powered Skin Analysis Web App

A modern web application that analyzes facial skin using computer vision and machine learning. Built with a React frontend, Node.js backend, and Python-based ML pipeline, SkinAnalysis provides actionable insights such as acne estimation, dark-circle detection, skin tone evaluation, and visual improvement recommendations.

## Table of Contents
- Features
- Demo & Screenshots
- Architecture
- Tech Stack
- Quick Start
- Project Structure
- Usage
- Contributing
- License

## Features
- Real-time camera capture and image upload
- Acne severity estimation and lesion localization
- Dark-circle detection and quantification
- Skin tone classification and scoring
- Visual comparison between baseline and improved results
- PDF report generation and export
- Secure user authentication and report history

## Demo & Screenshots
Add screenshots or a short demo GIF here to showcase the UI and typical analysis results (place images in `client/public` and reference them).

## Architecture
The app is split into three main components:

- Frontend (`client`): React app that handles user interaction, webcam capture, and visualizations.
- Backend (`server`): Node.js + Express API that manages authentication, report persistence, and file uploads.
- ML Pipeline (`python`): Python modules and models that process images, run inference, and generate reports.

## Tech Stack
- Frontend: React, Vite, Tailwind/CSS (as used in project)
- Backend: Node.js, Express, MySQL (or configured DB)
- ML: Python, TensorFlow Lite / Task API models
- Dev: Vite, ESLint, Jest (where applicable)

## Quick Start
Prerequisites:

- Node.js 16+ and npm or yarn
- Python 3.8+
- Git

Clone the repository:

```bash
git clone https://github.com/your-org/SkinAnalysis.git
cd SkinAnalysis
```

1) Install and run the backend server

```bash
cd server
npm install
# create a .env based on server/.env.example (see Notes)
npm run dev
```

2) Install and run the frontend

```bash
cd ../client
npm install
npm run dev
```

3) Set up the Python ML pipeline

```bash
cd ../python
python -m venv .venv
# On Windows
.venv\Scripts\activate
# On macOS / Linux
source .venv/bin/activate
pip install -r requirements.txt
# optionally run individual modules or CLI helper
python analyze_cli.py --help
```

## Environment & Configuration
- Backend environment variables (example): `PORT`, `DB_HOST`, `DB_USER`, `DB_PASS`, `JWT_SECRET`, `UPLOAD_DIR`.
- Frontend environment variables (example): `VITE_API_BASE_URL`.
- Place large ML model files under `python/models` (already included or download as needed).

## Project Structure

- `client/` — React frontend (UI components, pages, API client)
- `server/` — Node.js API (routes, controllers, models, middleware)
- `python/` — ML pipeline and inference code (models, detectors, estimators)
- `uploads/` — saved captures and generated reports
- `output/` — pipeline outputs and artifacts

## Usage

- Register or log in via the frontend.
- Capture a live photo with the webcam or upload an image.
- Review the analysis dashboard, view charts and comparison cards.
- Export reports as PDF or save results to your account.

## Contributing
- File issues for bugs or feature requests.
- Fork the repo, create a branch, and open a pull request.
- Keep commits focused and include tests where applicable.

## Notes
- Ensure Python model dependencies match the versions in `python/requirements.txt`.
- For production deployment, configure secure storage for uploads and use HTTPS.

## License
Add your preferred license here (e.g., MIT). If you need a license file, create `LICENSE` in the repo.

---



