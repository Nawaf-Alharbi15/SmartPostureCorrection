# Smart Posture Correction

An AI-powered application that monitors sitting posture in real time using a webcam and provides audio alerts when poor posture is detected.

## Features

- Real-time body landmark detection.
- Automatic sitting direction detection.
- Good and bad posture classification.
- Real-time posture angle calculation.
- Audio alerts for poor posture.

## Technologies

- Python
- OpenCV
- MediaPipe
- NumPy

## Installation

Clone the repository:

```bash
git clone https://github.com/Nawaf-Alharbi15/SmartPostureCorrection.git
cd SmartPostureCorrection
```

Create a virtual environment:

```bash
python -m venv .venv
```

Activate the virtual environment on Windows:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install the required dependencies:

```bash
pip install -r requirements.txt
```

## Usage

Run the application:

```bash
python main.py
```

- Green: Good posture.
- Red: Bad posture.
- Audio alert: Poor posture detected.
- Press Q to exit.

## Upcoming Features

- Session duration tracking.
- Posture statistics and reports.
- Health awareness recommendations.
- Graphical user interface.

## Project Status

Under Development.

## Academic Project

CPIT-380 — Multimedia

King Abdulaziz University

Faculty of Computing and Information Technology

## Disclaimer

This application is intended for educational and posture awareness purposes. It is not a medical diagnostic tool.
