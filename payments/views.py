from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.contrib import messages
from users.decorators import role_required
from django.conf import settings
from datetime import datetime
from .vnpay import vnpay

from .models import Payment


@login_required
def payment_list(request):
    if request.user.role == 'admin' or request.user.is_superuser:
        payments = Payment.objects.all().order_by("-payment_date")
    else:
        if hasattr(request.user, 'student_profile'):
            payments = Payment.objects.filter(student=request.user.student_profile).order_by("-payment_date")
        else:
            payments = Payment.objects.none()
            
    return render(request, "payments/list.html", {"payments": payments})


@role_required("admin")
def verify_payment(request, pk):
    payment = get_object_or_404(Payment, pk=pk)
    if payment.status == 'pending':
        payment.status = 'paid'
        payment.save()
        messages.success(request, f"Payment for {payment.student.name} verified.")
    return redirect("payments:payment_list")


@role_required("admin")
def payment_create(request):
    from .forms import PaymentForm
    if request.method == "POST":
        form = PaymentForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Tạo hóa đơn thanh toán thành công.")
            return redirect("payments:payment_list")
    else:
        form = PaymentForm()
    return render(request, "payments/form.html", {"form": form})


@login_required
def create_vnpay_payment(request, pk):
    payment = get_object_or_404(Payment, pk=pk, student__user=request.user)
    
    vnp = vnpay()
    vnp.requestData['vnp_Version'] = '2.1.0'
    vnp.requestData['vnp_Command'] = 'pay'
    vnp.requestData['vnp_TmnCode'] = settings.VNPAY_TMN_CODE
    vnp.requestData['vnp_Amount'] = int(payment.amount * 100)
    vnp.requestData['vnp_CurrCode'] = 'VND'
    vnp.requestData['vnp_TxnRef'] = str(payment.id)
    vnp.requestData['vnp_OrderInfo'] = f"Payment for bill #{payment.id}"
    vnp.requestData['vnp_OrderType'] = 'billpayment'
    vnp.requestData['vnp_Locale'] = 'vn'
    vnp.requestData['vnp_CreateDate'] = datetime.now().strftime('%Y%m%d%H%M%S')
    vnp.requestData['vnp_IpAddr'] = request.META.get('REMOTE_ADDR')
    vnp.requestData['vnp_ReturnUrl'] = settings.VNPAY_RETURN_URL

    payment_url = vnp.get_payment_url(settings.VNPAY_PAYMENT_URL, settings.VNPAY_HASH_SECRET_KEY)
    return redirect(payment_url)


@login_required
def vnpay_return(request):
    vnp = vnpay()
    vnp.responseData = request.GET.dict()
    
    if vnp.validate_response(settings.VNPAY_HASH_SECRET_KEY):
        payment_id = vnp.responseData.get('vnp_TxnRef')
        response_code = vnp.responseData.get('vnp_ResponseCode')
        payment = get_object_or_404(Payment, pk=payment_id)
        
        if response_code == '00':
            payment.status = 'paid'
            payment.payment_date = datetime.now()
            payment.save()
            messages.success(request, "Thanh toán thành công qua VNPay!")
        else:
            messages.error(request, "Thanh toán không thành công. Mã lỗi: " + response_code)
    else:
        messages.error(request, "Sai chữ ký bảo mật từ VNPay.")
        
    return redirect('payments:payment_list')

