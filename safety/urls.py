from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('signup/', views.signup_view, name='signup'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('api/incidents/', views.get_incidents, name='get_incidents'),
    path('api/report/', views.report_incident, name='report_incident'),
    path('api/heatmap/', views.get_heatmap_data, name='get_heatmap_data'),
]
