from django.conf import settings
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils.http import urlsafe_base64_decode

from .decorators import role_required
from .forms import ProfileForm, RegisterForm
from .models import User
from django.db.models import Sum, Count, Q
from rooms.models import Room
from students.models import Student
from registrations.models import Registration
from payments.models import Payment


def home(request):
    return render(request, "home.html")


def register_view(request):
    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.role = "user"
            user.save()
            messages.success(request, "Đăng ký thành công. Vui lòng đăng nhập.")
            return redirect("users:login")
    else:
        form = RegisterForm()
    return render(request, "users/register.html", {"form": form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect("users:dashboard")
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            request.session['show_welcome'] = True
            messages.success(request, "Đăng nhập thành công.")
            next_url = request.GET.get("next") or reverse("users:dashboard")
            return redirect(next_url)
        messages.error(request, "Sai tài khoản hoặc mật khẩu.")
    return render(request, "users/login.html")


def logout_view(request):
    logout(request)
    messages.info(request, "Bạn đã đăng xuất.")
    return redirect("users:home")



@login_required
def dashboard_view(request):
    # Stats for the top cards
    total_students = Student.objects.count()
    total_rooms = Room.objects.count()
    pending_registrations = Registration.objects.filter(status='pending').count()
    total_revenue = Payment.objects.filter(status='paid').aggregate(Sum('amount'))['amount__sum'] or 0
    
    # Data for charts
    # 1. Rooms by Building
    building_stats = Room.objects.values('building').annotate(count=Count('id'))
    building_labels = [item['building'] for item in building_stats]
    building_counts = [item['count'] for item in building_stats]
    
    # 2. Student Gender Distribution
    gender_stats = Student.objects.values('gender').annotate(count=Count('id'))
    gender_labels = [item['gender'].capitalize() for item in gender_stats]
    gender_counts = [item['count'] for item in gender_stats]
    
    # 3. Recent Activities (Rich aggregation)
    recent_students = Student.objects.order_by('-created_at')[:10]
    recent_payments = Payment.objects.order_by('-updated_at')[:10]
    recent_registrations = Registration.objects.order_by('-updated_at')[:10]

    activities = []
    
    # Students
    for s in recent_students:
        activities.append({
            'type': 'student',
            'title': 'New Student Enrolled',
            'description': f'{s.name} ({s.student_code}) joined the dormitory.',
            'date': s.created_at,
            'icon': 'fa-user-plus',
            'color': 'primary'
        })
        
    # Payments
    for p in recent_payments:
        title = "Payment Received"
        icon = "fa-money-bill-transfer"
        color = "emerald"
        
        if p.status == 'paid':
            title = "Payment Verified"
            icon = "fa-circle-check"
            color = "emerald"
        elif p.status == 'pending':
            title = "Payment Pending"
            icon = "fa-clock-rotate-left"
            color = "amber"
        else:
            title = "Payment Created"
            icon = "fa-file-invoice-dollar"
            color = "slate"

        activities.append({
            'type': 'payment',
            'title': title,
            'description': f'{p.amount:,.0f}₫ from {p.student.name} ({p.get_status_display()})',
            'date': p.updated_at,
            'icon': icon,
            'color': color
        })
        
    # Registrations
    for r in recent_registrations:
        title = "Room Request"
        icon = "fa-file-signature"
        color = "amber"
        
        if r.status == 'approved':
            title = "Request Approved"
            icon = "fa-check-double"
            color = "emerald"
        elif r.status == 'rejected':
            title = "Request Rejected"
            icon = "fa-ban"
            color = "red"
        
        activities.append({
            'type': 'registration',
            'title': title,
            'description': f'Room {r.room.room_number} for {r.student.name}',
            'date': r.updated_at,
            'icon': icon,
            'color': color
        })
    
    # Sort by date and take top 12
    activities = sorted(activities, key=lambda x: x['date'], reverse=True)[:12]

    context = {
        'stats': {
            'total_students': total_students,
            'total_rooms': total_rooms,
            'pending_registrations': pending_registrations,
            'total_revenue': total_revenue,
        },
        'chart_data': {
            'building_labels': building_labels,
            'building_counts': building_counts,
            'gender_labels': gender_labels,
            'gender_counts': gender_counts,
        },
        'activities': activities,
        'show_welcome': request.session.pop('show_welcome', False)
    }
    return render(request, "dashboard.html", context)


@login_required
def profile_view(request):
    if request.method == "POST":
        form = ProfileForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            user = form.save()
            if hasattr(user, 'student_profile') and user.avatar:
                user.student_profile.avatar = user.avatar
                user.student_profile.save()
            messages.success(request, "Cập nhật hồ sơ thành công.")
            return redirect("users:profile")
    else:
        form = ProfileForm(instance=request.user)
    return render(request, "users/profile.html", {"form": form})


@login_required
@role_required("admin")
def reports_view(request):
    # Fix: cannot filter by property current_room inside a queryset.
    total_residents = Student.objects.filter(registrations__status='approved').distinct().count()
    total_capacity = Room.objects.aggregate(Sum('capacity'))['capacity__sum'] or 0
    occupancy_rate = int((total_residents / total_capacity * 100)) if total_capacity > 0 else 0
    
    total_revenue = Payment.objects.filter(status='paid').aggregate(Sum('amount'))['amount__sum'] or 0
    pending_payments = Payment.objects.filter(status='unpaid').count()
    
    context = {
        'stats': {
            'total_residents': total_residents,
            'occupancy_rate': occupancy_rate,
            'total_revenue': total_revenue,
            'pending_payments': pending_payments,
        }
    }
    return render(request, "users/reports.html", context)

import openpyxl
from django.http import HttpResponse
from openpyxl.styles import Font, Alignment, PatternFill

@role_required("admin")
def export_excel_report(request):
    report_type = request.GET.get('type', 'students')
    response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    
    if report_type == 'students':
        response['Content-Disposition'] = 'attachment; filename="Students_Resident_Roster.xlsx"'
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Resident Roster"
        
        # Professional Styles
        header_fill = PatternFill(start_color="4F46E5", end_color="4F46E5", fill_type="solid")
        header_font = Font(bold=True, color="FFFFFF", size=12)
        center_align = Alignment(horizontal="center", vertical="center")
        border = openpyxl.styles.Border(
            left=openpyxl.styles.Side(style='thin'), 
            right=openpyxl.styles.Side(style='thin'), 
            top=openpyxl.styles.Side(style='thin'), 
            bottom=openpyxl.styles.Side(style='thin')
        )
        
        # Header Row
        headers = ['Code', 'Full Name', 'Gender', 'Phone Number', 'Building', 'Room', 'Status']
        ws.append(headers)
        for cell in ws[1]:
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = center_align
            cell.border = border
            
        # Data Rows
        for student in Student.objects.all().order_by('student_code'):
            room = student.current_room
            ws.append([
                student.student_code, 
                student.name, 
                student.get_gender_display(), 
                student.phone,
                room.building if room else "N/A",
                room.room_number if room else "N/A",
                "Resident" if room else "Pending Assignment"
            ])
            
        # Auto-resize columns
        for column in ws.columns:
            max_length = 0
            column_letter = column[0].column_letter
            for cell in column:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(str(cell.value))
                except: pass
            ws.column_dimensions[column_letter].width = max_length + 5
            
        wb.save(response)
        return response
    
    elif report_type == 'payments':
        response['Content-Disposition'] = 'attachment; filename="Financial_Summary_Report.xlsx"'
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Financial History"
        
        # Professional Styles
        header_fill = PatternFill(start_color="10B981", end_color="10B981", fill_type="solid")
        header_font = Font(bold=True, color="FFFFFF", size=12)
        center_align = Alignment(horizontal="center")
        
        # Header Row
        headers = ['Transaction ID', 'Student Name', 'Amount (₫)', 'Method', 'Status', 'Date']
        ws.append(headers)
        for cell in ws[1]:
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = center_align
            
        # Data Rows
        for payment in Payment.objects.all().order_by('-payment_date'):
            ws.append([
                f"TXN-{payment.id:05d}", 
                payment.student.name, 
                payment.amount, 
                payment.get_payment_method_display(), 
                payment.get_status_display(), 
                payment.payment_date.strftime("%Y-%m-%d %H:%M")
            ])
            
        # Currency formatting for Amount column (C)
        for row in range(2, ws.max_row + 1):
            ws[f'C{row}'].number_format = '#,##0" ₫"'
            
        # Auto-resize columns
        for column in ws.columns:
            max_length = 0
            column_letter = column[0].column_letter
            for cell in column:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(str(cell.value))
                except: pass
            ws.column_dimensions[column_letter].width = max_length + 5
            
        wb.save(response)
        return response
        
    return redirect('users:reports')


from django.contrib.auth import update_session_auth_hash
from django.contrib.auth.forms import PasswordChangeForm
@login_required
def settings_view(request):
    active_tab = request.GET.get('tab', 'account')
    
    if request.method == "POST":
        active_tab = request.POST.get('active_tab', 'account')
        if 'update_profile' in request.POST:
            profile_form = ProfileForm(request.POST, request.FILES, instance=request.user)
            password_form = PasswordChangeForm(user=request.user)
            if profile_form.is_valid():
                user = profile_form.save()
                if hasattr(user, 'student_profile') and user.avatar:
                    user.student_profile.avatar = user.avatar
                    user.student_profile.save()
                messages.success(request, "Account settings updated successfully.")
                return redirect("users:settings")
        elif 'change_password' in request.POST:
            active_tab = 'security'
            profile_form = ProfileForm(instance=request.user)
            password_form = PasswordChangeForm(user=request.user, data=request.POST)
            if password_form.is_valid():
                password_form.save()
                update_session_auth_hash(request, request.user)
                messages.success(request, "Password changed successfully.")
                return redirect("users:settings")
        elif 'update_notifications' in request.POST:
            active_tab = 'notifications'
            messages.success(request, "Notification preferences updated.")
            return redirect("users:settings")
    else:
        profile_form = ProfileForm(instance=request.user)
        password_form = PasswordChangeForm(user=request.user)
        
    context = {
        'profile_form': profile_form,
        'password_form': password_form,
        'active_tab': active_tab,
    }
    return render(request, "users/settings.html", context)


@login_required
def notifications_view(request):
    notifications = request.user.notifications.all().order_by("-created_at")
    return render(request, "users/notifications.html", {"notifications": notifications})



@role_required("admin")
def admin_user_list(request):
    users = User.objects.all().order_by("-created_at")
    return render(request, "users/admin_user_list.html", {"users": users})


def dev_reset_password(request):
    if not settings.DEBUG:
        return redirect("users:login")

    context = {}
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")
        user = get_object_or_404(User, username=username)
        user.set_password(password)
        user.save()
        messages.success(request, "Đặt lại mật khẩu dev thành công. Hãy đăng nhập bằng mật khẩu mới.")
        return redirect("users:login")
    return render(request, "users/dev_reset_password.html", context)


def error_404_view(request, exception):
    return render(request, '404.html', status=404)

def error_403_view(request, exception=None):
    return render(request, '403.html', status=403)
