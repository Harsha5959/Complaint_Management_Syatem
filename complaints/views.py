from django.shortcuts import render, redirect,get_object_or_404
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.models import User
from django.utils import timezone
from .models import Complaint
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.models import User
from django.core.paginator import Paginator


def is_admin(user):
    return user.is_staff


def home(request):
    return render(request, "complaints/home.html")


# -------- Admin checker --------
def is_admin(user):
    return user.is_staff


# -------- Student Signup --------
def student_signup(request):
    if request.method == "POST":
        reg_no = request.POST.get("reg_no")
        password = request.POST.get("password")
        confirm = request.POST.get("confirm_password")

        if password != confirm:
            messages.error(request, "Passwords do not match")
            return redirect("student_signup")

        if User.objects.filter(username=reg_no).exists():
            messages.error(request, "Registration number already exists")
            return redirect("student_signup")

        user = User.objects.create_user(username=reg_no, password=password)
        user.is_staff = False
        user.save()

        messages.success(request, "Account created successfully! Please login.")
        return redirect("student_login")

    return render(request, "complaints/student_signup.html")


# -------- Student Login --------
def student_login(request):
    if request.method == "POST":
        reg_no = request.POST.get("reg_no")
        password = request.POST.get("password")

        user = authenticate(request, username=reg_no, password=password)

        if user is not None and not user.is_staff:
            login(request, user)
            return redirect("home")

        messages.error(request, "Invalid registration number or password", extra_tags="student")
        return redirect("home")

    # No GET page for login – always use home
    return redirect("home")


def user_logout(request):
    logout(request)
    return redirect("home")



# -------- Submit Complaint --------
@login_required
def submit_complaint(request):
    if request.method == 'POST':
        category = request.POST.get('category')

        if category == "Other":
            category = request.POST.get('other_category')

        image = request.FILES.get('evidence_image')

        Complaint.objects.create(
            user=request.user,
            title=request.POST.get('title'),
            category=category,
            description=request.POST.get('description'),
            severity=request.POST.get('severity'),
            evidence_image=image
        )

        return render(request, 'complaints/success.html')

    return render(request, 'complaints/submit.html')


# -------- My Complaints (Student) --------
@login_required
def my_complaints(request):
    complaints = Complaint.objects.filter(user=request.user).order_by('-created_at')
    return render(request, "complaints/my_complaints.html", {
        "complaints": complaints
    })


@login_required
def edit_complaint(request, complaint_id):
    complaint = get_object_or_404(Complaint, id=complaint_id)

    # Only the owner can edit
    if complaint.user != request.user:
        messages.error(request, "You are not allowed to edit this complaint.")
        return redirect("my_complaints")

    # Optional: only allow editing while it's still open
    if complaint.status == "closed":
        messages.error(request, "Closed complaints cannot be edited.")
        return redirect("my_complaints")

    # For handling "Other" category
    FIXED_CATEGORIES = ['Hostel', 'Mess', 'Academics', 'Library', 'Transport']
    is_other = complaint.category not in FIXED_CATEGORIES
    other_category = complaint.category if is_other else ""

    if request.method == "POST":
        title = request.POST.get("title")
        category = request.POST.get("category")
        other_cat = request.POST.get("other_category")
        description = request.POST.get("description")
        severity = request.POST.get("severity")

        if category == "Other" and other_cat:
            category_value = other_cat
        else:
            category_value = category

        complaint.title = title
        complaint.category = category_value
        complaint.description = description
        complaint.severity = severity

        # Replace evidence image only if a new one is uploaded
        new_image = request.FILES.get("evidence_image")
        if new_image:
            complaint.evidence_image = new_image

        complaint.save()
        messages.success(request, "Complaint updated successfully.")
        return redirect("my_complaints")

    context = {
        "complaint": complaint,
        "is_other": is_other,
        "other_category": other_category,
    }
    return render(request, "complaints/edit_complaint.html", context)

# -------- Admin Dashboard --------
@user_passes_test(is_admin)
def admin_dashboard(request):
    status_filter = request.GET.get('status')
    severity_filter = request.GET.get('severity')

    complaints_qs = Complaint.objects.all().order_by('-created_at')

    # Apply filters to queryset
    if status_filter and status_filter != "all":
        complaints_qs = complaints_qs.filter(status=status_filter)

    if severity_filter and severity_filter != "all":
        complaints_qs = complaints_qs.filter(severity=severity_filter)

    page_number = request.GET.get('page')
    paginator = Paginator(complaints_qs, 5)  # 5 complaints per page
    page_obj = paginator.get_page(page_number)

    # Stats on ALL complaints (not paginated, not filtered)
    total_count = Complaint.objects.count()
    open_count = Complaint.objects.filter(status='open').count()
    closed_count = Complaint.objects.filter(status='closed').count()
    high_severity_count = Complaint.objects.filter(severity='high').count()

    return render(request, "complaints/admin_dashboard.html", {
        "page_obj": page_obj,                    # 👈 use this in template
        "total_count": total_count,
        "open_count": open_count,
        "closed_count": closed_count,
        "high_severity_count": high_severity_count,
        "status_filter": status_filter,
        "severity_filter": severity_filter,
    })



# -------- Update Status (Admin) --------
@user_passes_test(is_admin)
def update_status(request, complaint_id):
    complaint = Complaint.objects.get(id=complaint_id)

    if request.method == "POST":
        new_status = request.POST.get("status")
        complaint.status = new_status

        if new_status == "closed":
            complaint.resolved_at = timezone.now()

        complaint.save()

    return redirect("admin_dashboard")


def admin_login(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        user = authenticate(request, username=username, password=password)

        if user is not None and user.is_staff:
            login(request, user)
            return redirect("admin_dashboard")

        messages.error(request, "Invalid admin credentials", extra_tags="admin")
        return redirect("home")

    return redirect("home")


@user_passes_test(is_admin)
def create_admin(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")
        confirm = request.POST.get("confirm_password")

        if password != confirm:
            messages.error(request, "Passwords do not match")
            return redirect("create_admin")

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists")
            return redirect("create_admin")

        # create new admin user
        user = User.objects.create_user(username=username, password=password)
        user.is_staff = True         
        user.save()

        messages.success(request, "New admin created successfully!")
        return redirect("admin_dashboard")

    return render(request, "complaints/create_admin.html")


@user_passes_test(is_admin)
def complaint_detail(request, complaint_id):
    complaint = get_object_or_404(Complaint, id=complaint_id)

    return render(request, "complaints/complaint_detail.html", {
        "complaint": complaint,
    })