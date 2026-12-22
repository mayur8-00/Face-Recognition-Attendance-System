import json
from datetime import date
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import IntegrityError
from django.http import JsonResponse
from django.shortcuts import get_object_or_404,redirect,render
from django.utils import timezone
from django.views.decorators.http import require_POST
from .forms import PersonForm
from .models import Attendance,FaceSample,Person
from .services import decode_data_url,detect_faces,recognize_face,save_face_sample,train_recognizer
@login_required
def dashboard(request):
    today=timezone.localdate()
    return render(request,"attendance/dashboard.html",{"people_count":Person.objects.filter(is_active=True).count(),"today_count":Attendance.objects.filter(date=today).count(),"sample_count":FaceSample.objects.count(),"recent":Attendance.objects.select_related("person")[:8]})
@login_required
def people_list(request): return render(request,"attendance/people.html",{"people":Person.objects.all()})
@login_required
def person_create(request):
    form=PersonForm(request.POST or None)
    if request.method=="POST" and form.is_valid():
        form.save(); messages.success(request,"Person added. Enroll face samples next."); return redirect("people")
    return render(request,"attendance/person_form.html",{"form":form})
@login_required
def enroll_page(request,person_id):
    person=get_object_or_404(Person,pk=person_id,is_active=True)
    return render(request,"attendance/enroll.html",{"person":person})
@login_required
@require_POST
def enroll_api(request,person_id):
    person=get_object_or_404(Person,pk=person_id,is_active=True)
    try:
        frames=json.loads(request.body).get("images",[])
        if not isinstance(frames,list) or not 3<=len(frames)<=20: return JsonResponse({"ok":False,"error":"Send between 3 and 20 samples."},status=400)
        saved=0
        for data_url in frames:
            frame=decode_data_url(data_url); gray,faces=detect_faces(frame)
            if len(faces)==1:
                x,y,w,h=faces[0]; save_face_sample(person,gray[y:y+h,x:x+w]); saved+=1
        if saved<3: return JsonResponse({"ok":False,"error":f"Only {saved} usable samples. Keep one face centered and try again."},status=400)
        total=train_recognizer()
        return JsonResponse({"ok":True,"saved":saved,"training_samples":total})
    except (ValueError,RuntimeError,json.JSONDecodeError) as exc: return JsonResponse({"ok":False,"error":str(exc)},status=400)
@login_required
def camera_page(request): return render(request,"attendance/camera.html")
@login_required
@require_POST
def detect_api(request):
    try:
        frame=decode_data_url(json.loads(request.body).get("image",""))
        gray,faces=detect_faces(frame); output=[]
        for x,y,w,h in faces:
            person,distance=recognize_face(gray[y:y+h,x:x+w])
            item={"x":int(x),"y":int(y),"w":int(w),"h":int(h),"name":person.full_name if person else "Unknown","employee_id":person.employee_id if person else None,"recognized":bool(person),"distance":round(distance,2) if distance is not None else None,"attendance":None}
            if person:
                try:
                    record,created=Attendance.objects.get_or_create(person=person,date=timezone.localdate(),defaults={"check_in":timezone.now(),"confidence":distance or 0})
                    item["attendance"]="Attendance marked" if created else "Already marked today"
                except IntegrityError: item["attendance"]="Already marked today"
            output.append(item)
        return JsonResponse({"ok":True,"faces":output,"count":len(output)})
    except (ValueError,RuntimeError,json.JSONDecodeError) as exc: return JsonResponse({"ok":False,"error":str(exc)},status=400)
@login_required
def attendance_list(request):
    records=Attendance.objects.select_related("person")
    selected=request.GET.get("date","")
    if selected:
        try: records=records.filter(date=date.fromisoformat(selected))
        except ValueError: messages.error(request,"Invalid date filter.")
    return render(request,"attendance/history.html",{"records":records[:300],"selected_date":selected})
@login_required
@require_POST
def deactivate_person(request,person_id):
    person=get_object_or_404(Person,pk=person_id); person.is_active=False; person.save(update_fields=["is_active"])
    try: train_recognizer()
    except ValueError: pass
    messages.success(request,"Person deactivated. Recognition model refreshed where samples remain.")
    return redirect("people")
