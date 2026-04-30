"""
URL configuration for market project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/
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
from django.contrib import admin
from django.urls import path ,include
from uzum.views import home
from uzum import views
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.home, name='home'),
    path('RegisterTeacher/' , views.RegisterTeacher, name='RegisterTeacher'),
    path('RegisterUser/', views.RegisterUser, name='RegisterUser'),
    path('user/login/', views.user_login, name='user_login'),
    path('teacher/login/', views.teacher_login, name='teacher_login'),
    path('logout/' , views.logout, name='logout'),
    path('profile/' , views.profile, name='profile'),
    path('edit/user/', views.edituser, name='edit_user'),
    path('GeneralCategoryDetail/<slug:slug>/', views.GeneralCategoryDetail, name='GeneralCategoryDetail'),
    path('SubCategoryDetail/<slug:slug>/', views.SubCategoryDetail, name='SubCategoryDetail'),
    path('language_category_detail/<slug:slug>/', views.language_category_detail, name='language_category_detail'),
    path('Courseview/<slug:slug>/', views.Courseview, name='Courseview'),
    path('addcourse/', views.addcourse, name='addcourse'),
    path('editteacher/', views.editteacher, name='editteacher'),
    path('lessondetail/<slug:slug>/', views.LessonDetail, name='lessondetail'),
    path('EditCourse/<slug:slug>/', views.EditCourse, name='EditCourse'),
    path('AddLesson/', views.AddLesson, name='AddLesson'),
    path('EditLesson/<int:id>/', views.EditLesson, name='EditLesson'),
    path('AddQuestion/', views.AddQuestion, name='AddQuestion'),
    path('test/<slug:slug>/', views.test_detail, name='test_detail'),
    path('test/<slug:slug>/take/', views.take_test, name='take_test'),
    path('test/<slug:slug>/result/', views.test_result, name='test_result'),

]
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
