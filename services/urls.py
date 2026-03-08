from django.urls import path
from . import views
from django.contrib.auth import views as auth_views

urlpatterns = [
   
 
    path('logout/', views.logout_view, name='logout'),

    # Dashboards
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),
    
    path('user/dashboard/', views.user_dashboard, name='user_dashboard'),

    path('mechanic/home/', views.mechanic_home, name='mechanic_home'),
    path('mechanic/history/', views.mechanic_history, name='mechanic_history'),
    path('mechanic/help/', views.mechanic_help, name='mechanic_help'),
    # Main pages
    #path('', views.home_view, name='home'),
    path('', views.home_view, name='home2'),
    path('services/', views.services_view, name='services'),
    path('profile/', views.profile_view, name='profile'),
    path('profile/edit/', views.edit_profile_view, name='edit_profile'),
    path('history/', views.history_view, name='history'),
    path('history/edit/<int:app_id>/', views.edit_service_view, name='edit_service'),
    path('history/delete/<int:service_id>/', views.delete_service_view, name='delete_service'),
    path('help/', views.help_view, name='help'),
    path('all-bookings/', views.all_bookings_view, name='all_bookings'),
    path('assign-job/<int:job_id>/', views.assign_job_view, name='assign_job'),
    path("forgot-password/", views.forgot_password, name="forgot_password"),
    path("reset-password/<str:username>/", views.reset_password, name="reset_password"),
    path('password_reset/', auth_views.PasswordResetView.as_view(), name='password_reset'),
    path('password_reset/done/', auth_views.PasswordResetDoneView.as_view(), name='password_reset_done'),
    path('reset/<uidb64>/<token>/', auth_views.PasswordResetConfirmView.as_view(), name='password_reset_confirm'),
    path('reset/done/', auth_views.PasswordResetCompleteView.as_view(), name='password_reset_complete'),
    #path('total-users/', views.total_view, name='total_users'),
    path('Create_Mechanic/', views.create_mechanic_view, name='Create_Mechanic'),
    path("Recent_Services_Request/", views.admin_total_services, name="Recent_Services_Request"),
    path('admin/mechanic-work/', views.admin_mechanic_work, name='admin_mechanic_work'),
    path("payments/history/", views.user_payments_history, name="user_payments_history"),
    path("payments/<int:service_id>/", views.payments_throught_online, name="payments_throught_online"),
    path("assign_job/",views.assign_job_view,name="assign_job"),
    path("assigned-jobs/", views.assigned_jobs_view, name="assigned_jobs"),
    path("payments/", views.admin_payments, name="admin_payments"),
    path("total-users/", views.all_customers_view, name="total_users"),
    path("manage-mechanics/", views.manage_mechanics, name="manage_mechanics"),
    path("delete-mechanic/<int:mechanic_id>/", views.delete_mechanic, name="delete_mechanic"),
    path("invoice/<int:invoice_id>/", views.view_invoice, name="view_invoice"),
    #path("payments_online/", views.payments_views, name="payments_online"),
    path("payments_online/<int:service_id>/", views.payments_throught_online, name="payments_online"),
    path("invoice/<int:invoice_id>/", views.view_invoice, name="invoice"),
    path("invoice/pay/<int:invoice_id>/", views.pay_invoice, name="pay_invoice"),
    path("change-password/", views.change_password_view, name="change_password"),
    path("unauthorized/", views.role_required, name="unauthorized"),

    path("payments/options/<int:invoice_id>/", views.payment_options, name="payment_options"),
    path("payments/upi/<int:invoice_id>/", views.payment_upi, name="payment_upi"),
    path("payments/card/<int:invoice_id>/", views.payment_card, name="payment_card"),
    path("payments/success/<int:invoice_id>/", views.payment_success, name="payment_success"),
    path("invoice/download/<int:invoice_id>/", views.download_invoice, name="download_invoice"),
    path("payments-report/", views.admin_payments_report, name="admin_payments_report"),
    path("dashboard/services/", views.admin_services, name="admin_services"),
    path("dashboard/services/add/", views.add_service_type, name="add_service_type"),
    path("dashboard/services/delete/<int:id>/", views.delete_service_type, name="delete_service_type"),
    path("services/edit/<int:service_id>/", views.edit_service_type, name="edit_service_type"),
    path("services/delete/<int:service_id>/", views.delete_service_type, name="delete_service"),
    path("admin/payments/download/", views.download_payments_report, name="download_payments_report"),
#path("admin-dashboard/payments/report/", views.admin_payments_report, name="admin_payments_report"),
    path("dashboard/payments/report/download/pdf/", views.admin_download_payments_pdf, name="admin_download_payments_pdf"),
   



]

