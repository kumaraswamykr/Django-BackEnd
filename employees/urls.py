
from django.urls import path , include
from .import views
from django.conf.urls.static import static
from django.conf import settings



urlpatterns = [
   
    path('login/', views.login_view),
    path('addemployee/', views.add_employee),
    path('getnextemployeenumber/', views.get_next_employee_number),
    path('getempDetails/', views.get_employee),
 
   
] 


