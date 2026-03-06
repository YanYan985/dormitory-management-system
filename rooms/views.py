from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from users.decorators import role_required

from students.models import Student
from registrations.models import Registration

from .models import Room


def room_list(request):
    query = request.GET.get("q") or ""
    building = request.GET.get("building") or ""
    sort = request.GET.get("sort") or "price"

    rooms = Room.objects.all()
    if query:
        rooms = rooms.filter(room_number__icontains=query)
    if building:
        rooms = rooms.filter(building__icontains=building)
    if sort == "price":
        rooms = rooms.order_by("price")
    elif sort == "-price":
        rooms = rooms.order_by("-price")

    paginator = Paginator(rooms, 10)
    page_obj = paginator.get_page(request.GET.get("page"))

    context = {
        "page_obj": page_obj,
        "query": query,
        "building": building,
        "sort": sort,
    }
    return render(request, "rooms/room_list.html", context)


@login_required
def room_detail(request, pk):
    room = get_object_or_404(Room, pk=pk)
    # Get current students in this room
    registrations = Registration.objects.filter(room=room, status='approved')
    available_beds = room.capacity - registrations.count()
    return render(request, "rooms/room_detail.html", {
        "room": room,
        "registrations": registrations,
        "available_beds": available_beds
    })


@role_required("admin")
def room_admin_list(request):
    query = request.GET.get("q") or ""
    building = request.GET.get("building") or ""
    
    rooms = Room.objects.all().order_by("building", "room_number")
    if query:
        rooms = rooms.filter(room_number__icontains=query)
    if building:
        rooms = rooms.filter(building__icontains=building)
        
    context = {
        "rooms": rooms,
        "query": query,
        "building": building,
    }
    return render(request, "rooms/room_admin_list.html", context)


@role_required("admin")
def room_create(request):
    if request.method == "POST":
        room_number = request.POST.get("room_number")
        building = request.POST.get("building")
        capacity = request.POST.get("capacity") or 0
        price = request.POST.get("price") or 0
        status = request.POST.get("status") or "available"
        room_image = request.FILES.get("room_image")
        
        Room.objects.create(
            room_number=room_number,
            building=building,
            capacity=capacity,
            price=price,
            status=status,
            room_image=room_image,
        )
        return redirect("rooms:room_admin_list")
    return render(request, "rooms/room_form.html")


@role_required("admin")
def room_update(request, pk):
    room = get_object_or_404(Room, pk=pk)
    if request.method == "POST":
        room.room_number = request.POST.get("room_number")
        room.building = request.POST.get("building")
        room.capacity = request.POST.get("capacity") or 0
        room.price = request.POST.get("price") or 0
        room.status = request.POST.get("status") or room.status
        if request.FILES.get("room_image"):
            room.room_image = request.FILES.get("room_image")
        room.save()
        messages.success(request, f"Room {room.room_number} updated successfully.")
        return redirect("rooms:room_detail", pk=room.pk)
    return render(request, "rooms/room_form.html", {"room": room})


@role_required("admin")
def room_delete(request, pk):
    room = get_object_or_404(Room, pk=pk)
    if request.method == "POST":
        room.delete()
        return redirect("rooms:room_admin_list")
    return render(request, "rooms/room_confirm_delete.html", {"room": room})

