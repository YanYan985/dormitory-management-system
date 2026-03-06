from django import forms
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.contrib import messages
from users.decorators import role_required

from .models import Registration
from rooms.models import Room
from students.models import Student


class RegistrationForm(forms.ModelForm):
    class Meta:
        model = Registration
        fields = ["student", "room"]


@login_required
def registration_list(request):
    if request.user.role == 'admin' or request.user.is_superuser:
        registrations = Registration.objects.all().order_by("-registration_date")
    else:
        # For students, only show their own registrations
        if hasattr(request.user, 'student_profile'):
            registrations = Registration.objects.filter(student=request.user.student_profile).order_by("-registration_date")
        else:
            registrations = Registration.objects.none()

    if request.method == "POST":
        form = RegistrationForm(request.POST)
        if form.is_valid():
            form.instance.status = "pending"
            form.save()
            messages.success(request, "Registration submitted successfully.")
            return redirect("registrations:registration_list")
    else:
        initial = {}
        room_id = request.GET.get('room')
        if room_id:
            initial['room'] = room_id
        
        # If student, pre-fill student field too
        if hasattr(request.user, 'student_profile'):
            initial['student'] = request.user.student_profile
            
        form = RegistrationForm(initial=initial)
    
    return render(request, "registrations/list.html", {
        "form": form,
        "registrations": registrations
    })


@role_required("admin")
def approve_registration(request, pk):
    registration = get_object_or_404(Registration, pk=pk)
    if registration.status == 'pending':
        # Check room capacity
        if registration.room.current_occupancy < registration.room.capacity:
            registration.status = 'approved'
            registration.save()
            
            # Update room occupancy
            registration.room.current_occupancy += 1
            if registration.room.current_occupancy >= registration.room.capacity:
                registration.room.status = 'full'
            registration.room.save()
            
            messages.success(request, f"Registration for {registration.student.name} approved.")
        else:
            messages.error(request, "Room is already full.")
    return redirect("registrations:registration_list")


@role_required("admin")
def reject_registration(request, pk):
    registration = get_object_or_404(Registration, pk=pk)
    if registration.status == 'pending':
        registration.status = 'rejected'
        registration.save()
        messages.warning(request, f"Registration for {registration.student.name} rejected.")
    return redirect("registrations:registration_list")

