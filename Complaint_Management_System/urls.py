"""
URL configuration for Complaint_Management_System project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from django.conf import settings
from django.conf.urls.static import static
from complaints.views import admin_login


from complaints.views import (
    submit_complaint,
    admin_dashboard,
    update_status,
    student_signup,
    student_login,
    user_logout,
    my_complaints,
    home,
    create_admin,
    complaint_detail,
    edit_complaint,
)

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', home, name='home'),


    # student
    path('student-signup/', student_signup, name='student_signup'),
    path('student-login/', student_login, name='student_login'),
    path('logout/', user_logout, name='logout'),

    # complaints
    path('submit/', submit_complaint, name='submit_complaint'),
    path('my-complaints/', my_complaints, name='my_complaints'),
    path('edit-complaint/<int:complaint_id>/', edit_complaint, name='edit_complaint'),

    # admin dashboard
    path('admin-login/', admin_login, name='admin_login'),
    path('admin-dashboard/', admin_dashboard, name='admin_dashboard'),
    path('update-status/<int:complaint_id>/', update_status, name='update_status'),
    path('create-admin/', create_admin, name='create_admin'),
    path('complaint/<int:complaint_id>/', complaint_detail, name='complaint_detail'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
