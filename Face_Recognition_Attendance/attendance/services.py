import json, base64, threading
from pathlib import Path
import cv2, numpy as np
from django.conf import settings
from django.core.files.base import ContentFile
from .models import FaceSample,Person
MODEL_DIR=Path(settings.MEDIA_ROOT)/"recognition"
MODEL_PATH=MODEL_DIR/"lbph_model.yml"
LABELS_PATH=MODEL_DIR/"labels.json"
_train_lock=threading.Lock()
def get_face_cascade():
    cascade=cv2.CascadeClassifier(str(Path(cv2.data.haarcascades)/"haarcascade_frontalface_default.xml"))
    if cascade.empty(): raise RuntimeError("OpenCV Haar Cascade could not be loaded.")
    return cascade
def decode_data_url(data_url):
    if not isinstance(data_url,str) or "," not in data_url: raise ValueError("Invalid image data.")
    header,encoded=data_url.split(",",1)
    if "image/" not in header: raise ValueError("Only image data is accepted.")
    raw=base64.b64decode(encoded,validate=True)
    frame=cv2.imdecode(np.frombuffer(raw,dtype=np.uint8),cv2.IMREAD_COLOR)
    if frame is None: raise ValueError("Could not decode image.")
    return frame
def detect_faces(frame):
    gray=cv2.cvtColor(frame,cv2.COLOR_BGR2GRAY)
    gray=cv2.equalizeHist(gray)
    faces=get_face_cascade().detectMultiScale(gray,scaleFactor=1.1,minNeighbors=5,minSize=(80,80))
    return gray,faces
def save_face_sample(person,face_gray):
    face=cv2.resize(face_gray,(200,200))
    ok,encoded=cv2.imencode(".jpg",face)
    if not ok: raise ValueError("Could not encode face sample.")
    sample=FaceSample(person=person)
    sample.image.save(f"{person.employee_id}_{FaceSample.objects.filter(person=person).count()+1}.jpg",ContentFile(encoded.tobytes()),save=True)
    return sample
def train_recognizer():
    if not hasattr(cv2,"face"): raise RuntimeError("Install opencv-contrib-python; cv2.face is unavailable.")
    with _train_lock:
        images,labels=[],[]
        label_map={}
        for person in Person.objects.filter(is_active=True).prefetch_related("face_samples"):
            for sample in person.face_samples.all():
                image=cv2.imread(sample.image.path,cv2.IMREAD_GRAYSCALE)
                if image is not None:
                    images.append(cv2.resize(image,(200,200)))
                    labels.append(int(person.pk))
                    label_map[str(person.pk)]=person.pk
        if not images: raise ValueError("No face samples found. Enroll a person first.")
        model=cv2.face.LBPHFaceRecognizer_create()
        model.train(images,np.array(labels,dtype=np.int32))
        MODEL_DIR.mkdir(parents=True,exist_ok=True)
        model.write(str(MODEL_PATH))
        LABELS_PATH.write_text(json.dumps(label_map),encoding="utf-8")
        return len(images)
def recognize_face(face_gray,threshold=70.0):
    if not MODEL_PATH.exists() or not LABELS_PATH.exists(): return None,None
    model=cv2.face.LBPHFaceRecognizer_create()
    model.read(str(MODEL_PATH))
    label_map=json.loads(LABELS_PATH.read_text(encoding="utf-8"))
    label,distance=model.predict(cv2.resize(face_gray,(200,200)))
    person_id=label_map.get(str(label))
    if person_id is None or distance>threshold: return None,float(distance)
    try: return Person.objects.get(pk=person_id,is_active=True),float(distance)
    except Person.DoesNotExist: return None,float(distance)
