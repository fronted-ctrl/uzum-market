from django.contrib import admin
from django.contrib.admin import ModelAdmin

from .models import *



@admin.register(Tila)
class TilaAdmin(admin.ModelAdmin):
    list_display = ('name', 'created_at',)
    list_filter = ('name',)
    search_fields = ('name',)
    prepopulated_fields = {'slug': ('name',)}

@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ('username','name', 'email','created_at','image','language')
    list_filter = ('username','name', 'email',)
    search_fields = ('name',)
    prepopulated_fields = {'slug': ('name',)}


from django.contrib import admin
@admin.register(Role)
class Role(admin.ModelAdmin):
    list_display = ('name',)
    list_filter = ('name',)
    search_fields = ('name',)
    prepopulated_fields = {'slug': ('name',)}

@admin.register(Skill)
class SkillAdmin(admin.ModelAdmin):
    list_display = ('name','created_at',)
    list_filter = ('name',)
    search_fields = ('name',)
    prepopulated_fields = {'slug': ('name',)}


@admin.register(Teacher)
class TeacherAdmin(admin.ModelAdmin):
    list_display = ('name','created_at','image','username','email')
    list_filter = ('name','language')
    search_fields = ('name',)
    prepopulated_fields = {'slug': ('name',)}


@admin.register(GeneralCategory)
class GeneralCategoryAdmin(admin.ModelAdmin):
    list_display = ('name','created_at','image','description')
    list_filter = ('name',)
    search_fields = ('name',)
    prepopulated_fields = {'slug': ('name',)}

@admin.register(SubCategorie)
class SubCategorieAdmin(admin.ModelAdmin):
    list_display = ('name','created_at','image','description')
    list_filter = ('name',)
    search_fields = ('name',)
    prepopulated_fields = {'slug': ('name',)}

@admin.register(LanguageCategory)
class LanguageCategoryAdmin(admin.ModelAdmin):
    list_display = ('name','created_at','image','description','category')
    list_filter = ('name',)
    prepopulated_fields = {'slug': ('name',)}
    search_fields = ('name',)

@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ('name','created_at','image','teacher','description','category','slug')
    list_filter = ('name',)
    search_fields = ('name',)
    prepopulated_fields = {'slug': ('name',)}

@admin.register(Lesson)
class LessonAdmin(admin.ModelAdmin):
    list_display = ('name','created_at','image1','description','teacher')
    list_filter = ('name','teacher')
    search_fields = ('name','teacher')
    prepopulated_fields = {'slug': ('name',)}

@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ('name','created_at','image','question','teacher')
    list_filter = ('name',)
    search_fields = ('name',)
    prepopulated_fields = {'slug': ('name',)}


@admin.register(Test)
class TestAdmin(admin.ModelAdmin):
    list_display = ('name','description','lesson')
    list_filter = ('name',)
    search_fields = ('name',)
    prepopulated_fields = {'slug': ('name',)}

@admin.register(Answered_question)
class Answered_questionAdmin(admin.ModelAdmin):
    list_display = ('name','user')
    list_filter = ('name',)
    search_fields = ('name',)
    prepopulated_fields = {'slug': ('name',)}
