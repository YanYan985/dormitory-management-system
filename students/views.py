from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from users.decorators import role_required

from .models import Student

def student_list(request):
    query = request.GET.get("q") or ""
    qs = Student.objects.all().order_by("student_code")
    if query:
        qs = qs.filter(Q(name__icontains=query) | Q(student_code__icontains=query))
    paginator = Paginator(qs, 10)
    page_obj = paginator.get_page(request.GET.get("page"))
    return render(request, "students/list.html", {"students": page_obj, "page_obj": page_obj})

@role_required("admin")
def student_create(request):
    if request.method == "POST":
        student_code = request.POST.get("student_code")
        name = request.POST.get("name")
        gender = request.POST.get("gender")
        phone = request.POST.get("phone")
        address = request.POST.get("address")
        avatar = request.FILES.get("avatar")
        
        Student.objects.create(
            student_code=student_code,
            name=name,
            gender=gender,
            phone=phone,
            address=address,
            avatar=avatar,
        )
        return redirect("students:student_list")
    return render(request, "students/student_form.html")

@role_required("admin")
def student_update(request, pk):
    student = get_object_or_404(Student, pk=pk)
    if request.method == "POST":
        student.student_code = request.POST.get("student_code")
        student.name = request.POST.get("name")
        student.gender = request.POST.get("gender")
        student.phone = request.POST.get("phone")
        student.address = request.POST.get("address")
        if request.FILES.get("avatar"):
            student.avatar = request.FILES.get("avatar")
        student.save()
        return redirect("students:student_list")
    return render(request, "students/student_form.html", {"student": student})

