# FaceAttend AI — Django Face Recognition Attendance

## Features
- Authenticated Django dashboard, people management and attendance history
- Browser webcam capture
- Haar Cascade face detection and OpenCV LBPH recognition
- Enroll 3–20 face samples per person; retrain model on enrollment
- One attendance record per person per local date

## Install on Windows PowerShell
Use Python 3.11 (recommended for the pinned OpenCV wheels):
```powershell
cd Face_Recognition_Attendance
py -3.11 -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```
If activation is blocked: `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`

Open http://127.0.0.1:8000/accounts/login/ and sign in with the superuser.

## Use
1. People → Add person.
2. Click Enroll face, allow browser camera, capture at least 3 samples (5–10 recommended).
3. Save samples & train.
4. Open Live Recognition and start camera.
5. Recognized active people are checked in once per day.
6. Review Attendance History or Django `/admin/`.

## URLs
- `/` dashboard
- `/people/` people management
- `/people/add/` add person
- `/camera/` live recognition
- `/attendance/` history
- `/admin/` Django administration

## Troubleshooting
- `cv2.face` requires `opencv-contrib-python`. Do not install `opencv-python` alongside it. If needed: `pip uninstall opencv-python opencv-contrib-python -y` then `pip install -r requirements.txt`.
- Camera works on localhost; deployed websites require HTTPS for browser camera access.
- LBPH distance threshold is 70 in `attendance/services.py`; lower distance is a closer match, not a calibrated probability. Lighting, pose and camera quality affect results.
- This is an educational starter, not a production biometric security system. LBPH has no liveness detection and may be fooled by photos. Obtain informed consent, limit access, protect image backups, define retention/deletion policies, and do not use as the sole basis for access, payroll or disciplinary decisions.
- Before deployment, configure HTTPS, secure cookies, environment secrets, a production database, rate limiting, audit logging and privacy/legal review.
