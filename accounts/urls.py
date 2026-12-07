from django.urls import path
from . import views
from django.contrib.auth import views as auth_views
from django.contrib.auth.decorators import login_required
from django.urls import reverse_lazy


urlpatterns = [
    # Authentication and signup
    path('signup/', views.access_request, name='signup'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),

    # Password reset
    path(
        'password-reset/',
        auth_views.PasswordResetView.as_view(
            template_name='accounts/password_reset.html',
            email_template_name='accounts/password_reset_email.html',
            subject_template_name='accounts/password_reset_subject.txt',
            success_url=reverse_lazy('password_reset_done'),
        ),
        name='password_reset'
    ),

    path(
        'password-reset/done/',
        auth_views.PasswordResetDoneView.as_view(
            template_name='accounts/password_reset_done.html'
        ),
        name='password_reset_done'
    ),

    path(
        'reset/<uidb64>/<token>/',
        auth_views.PasswordResetConfirmView.as_view(
            template_name='accounts/password_reset_confirm.html',
            success_url=reverse_lazy('password_reset_complete'),
        ),
        name='password_reset_confirm'
    ),

    path(
        'reset/done/',
        auth_views.PasswordResetCompleteView.as_view(
            template_name='accounts/password_reset_complete.html'
        ),
        name='password_reset_complete'
    ),

    # Change password (logged-in users)
    path(
        'change-password/',
        login_required(
            auth_views.PasswordChangeView.as_view(
                template_name='accounts/change_password.html',
                success_url=reverse_lazy('password_change_done')
            )
        ),
        name='password_change'
    ),

    path(
        'password-changed/',
        login_required(
            auth_views.PasswordChangeDoneView.as_view(
                template_name='accounts/password_changed.html'
            )
        ),
        name='password_change_done'
    ),

    # Access request status
    path('thank-you/', views.thank_you, name='thank_you'),
    path('request-status/', views.request_status_view, name='request_status'),

    # Admin approval
    path('admin/requests/', views.review_access_requests, name='review_access_requests'),
    path('admin/requests/approve/<int:request_id>/', views.approve_request, name='approve_request'),
]
