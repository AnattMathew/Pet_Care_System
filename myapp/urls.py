from django.urls import path
from . import views
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('', views.index, name='home'),
    path('about', views.aboutus, name='about'),
    
    # Authentication URLs
    path('url', views.userreg, name='register'),
    path('log', views.userlogin, name='log'),
    path('slog', views.stflog, name='staff_login'),
    path('forgot_password/', views.forgot_password, name='forgot_password'),
    path('reset_password/<str:token>/', views.reset_password, name='reset_password'),
    
    # User URLs
    path('user', views.user),
    path('appointments/', views.view_appointments, name='view_appointments'),
    path('bks/', views.bookings),
    path('app/<int:id>/', views.appoinment, name='app'),
    path('hser', views.homeSer, name='book_service'),
    
    # Staff URLs
    path('sreg', views.staffreg),
    path('stfpg', views.stfPage, name='stfpg'),
    path('task/', views.viewtask, name='view_task'),
    path('task_complete/<id>/', views.task_complete, name='task_complete'),
    
    # Admin URLs
    path('admins/', views.adminp),
    path('admins/services/', views.serDetails, name='admin_services'),
    path('admins/add-service/', views.addService, name='add_service'),
    path('admins/edit-services/', views.admineditservice, name='edit_services'),
    path('admins/edit-service/<id>/', views.editservice, name='edit_service'),
    path('admins/delete-service/<id>/', views.deleteservice, name='delete_service'),
    path('admins/staffs/', views.staffs, name='staff_list'),
    path('admins/new-staff/', views.new_staff, name='new_staff_list'),
    path('new_staff/', views.new_staff, name='new_staff'),
    path('app_staff/<id>/', views.app_staff, name='approve_staff'),
    path('rej_staff/<id>/', views.rej_staff, name='reject_staff'),
    path('admins/assign-works/', views.assign_works, name='assign_works'),
    
    # Service URLs
    path('serDet/', views.serDetails),
    path('search/', views.search, name='search'),
    path('payment/<int:appointment_id>/', views.initiate_payment, name='initiate_payment'),
    path('payment/success/', views.payment_success, name='payment_success'),
    path('payment/failed/', views.payment_failed, name='payment_failed'),
    path('appointments/delete/<int:id>/', views.delete_appointment, name='delete_appointment'),
    path('invoice/<str:payment_id>/', views.generate_invoice, name='generate_invoice'),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
