from django.urls import path
from . import views

app_name = 'accounts'

urlpatterns = [
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('signup/', views.signup_view, name='signup'),
    path('verify-and-set-password/', views.verify_and_set_password, name='verify_and_set_password'),
    path('send-invitation/', views.send_invitation, name='send_invitation'),
]

