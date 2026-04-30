from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.utils import timezone
from datetime import timedelta
from django.contrib.auth.hashers import make_password, check_password
from .models import *


# ==================== HOME VIEW ====================
def home(request):
    # Session dan rolni olish
    role = request.session.get('role_name')
    is_logged_in = request.session.get('is_logged_in', False)
    username = request.session.get('username')
    user_name = request.session.get('user_name')
    general_category = GeneralCategory.objects.all()

    # Boshlang'ich qiymatlar
    teacher = None
    courses = []
    lessons = []

    teacher_id = request.session.get('user_id')
    if teacher_id:
        try:
            teacher = Teacher.objects.get(id=teacher_id)
            courses = Course.objects.filter(teacher=teacher)[:6]  # Get last 6 courses
            lessons = Lesson.objects.filter(course__teacher=teacher)[:6]  # Get last 6 lessons
        except Teacher.DoesNotExist:
            # Teacher doesn't exist, clear the session
            teacher = None
            courses = []
            lessons = []
            # Optionally clear invalid session
            # request.session['user_id'] = None

    # Statistik ma'lumotlar
    total_users = User.objects.count()
    total_teachers = Teacher.objects.count()

    context = {
        'teacher': teacher,
        'courses': courses,
        'lessons': lessons,
        'role': role,
        'is_logged_in': is_logged_in,
        'username': username,
        'user_name': user_name,
        'total_users': total_users,
        'total_teachers': total_teachers,
        'current_time': timezone.now(),
        "category1": general_category,
    }

    return render(request, 'pages/home.html', context)



# ==================== TEACHER REGISTER VIEW ====================
def RegisterTeacher(request):
    if request.method == 'POST':
        # Ma'lumotlarni olish
        name = request.POST.get('name')
        username = request.POST.get('username')
        email = request.POST.get('email')
        languages = request.POST.getlist('language')
        skills = request.POST.getlist('skill')
        password = request.POST.get('password')
        image = request.FILES.get('image')

        # Validatsiya
        errors = []

        if not name:
            errors.append("Ism kiritilishi shart")
        if not username:
            errors.append("Username kiritilishi shart")
        if not email:
            errors.append("Email kiritilishi shart")
        if not password:
            errors.append("Parol kiritilishi shart")

        # Unique tekshiruvlari
        if Teacher.objects.filter(username=username).exists():
            errors.append(f"'{username}' username band!")

        if Teacher.objects.filter(email=email).exists():
            errors.append(f"'{email}' email band!")

        # Xatoliklar bo'lsa
        if errors:
            for error in errors:
                messages.error(request, error)

            tillar = Tila.objects.all()
            skills_list = Skill.objects.all()
            return render(request, 'form/teacher_register.html', {
                'tillar': tillar,
                'skills': skills_list,
                'old_data': request.POST
            })

        try:
            # Teacher yaratish
            teacher = Teacher.objects.create(
                name=name,
                username=username,
                email=email,
                image=image,
                password=make_password(password)
            )

            # ManyToMany ga qo'shish
            if languages:
                teacher.language.set(languages)
            if skills:
                teacher.skill.set(skills)

            messages.success(request, f"{teacher.name} muvaffaqiyatli qo'shildi!")
            return redirect('teacher_login')

        except Exception as e:
            messages.error(request, f"Xatolik yuz berdi: {str(e)}")
            tillar = Tila.objects.all()
            skills_list = Skill.objects.all()
            return render(request, 'form/teacher_register.html', {
                'tillar': tillar,
                'skills': skills_list,
                'old_data': request.POST
            })

    # GET so'rovi
    tillar = Tila.objects.all()
    skills_list = Skill.objects.all()
    return render(request, 'form/teacher_register.html', {
        'tillar': tillar,
        'skills': skills_list,
    })


# ==================== USER REGISTER VIEW ====================
def RegisterUser(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        username = request.POST.get('username')
        password = request.POST.get('password')
        email = request.POST.get('email')
        image = request.FILES.get('image')
        language_id = request.POST.get('language')

        # Validatsiya
        errors = []

        if not name:
            errors.append("Ism kiritilishi shart")
        if not username:
            errors.append("Username kiritilishi shart")
        if not password:
            errors.append("Parol kiritilishi shart")
        if not email:
            errors.append("Email kiritilishi shart")
        if not language_id:
            errors.append("Til tanlash shart")

        # Uniqligini tekshirish
        if User.objects.filter(username=username).exists():
            errors.append(f"'{username}' username band!")

        if User.objects.filter(email=email).exists():
            errors.append(f"'{email}' email band!")

        # Xatoliklar bo'lsa
        if errors:
            for error in errors:
                messages.error(request, error)

            tillar = Tila.objects.all()
            return render(request, 'form/user_register.html', {
                'tillar': tillar,
                'old_data': request.POST
            })

        try:
            language_object = Tila.objects.get(id=language_id)

            user = User.objects.create(
                username=username,
                email=email,
                name=name,
                password=make_password(password),
                language=language_object,
                image=image
            )

            messages.success(request, "Muvaffaqiyatli ro'yxatdan o'tdingiz!")
            return redirect('LoginUser')

        except Tila.DoesNotExist:
            messages.error(request, "Tanlangan til topilmadi!")
            tillar = Tila.objects.all()
            return render(request, 'form/user_register.html', {
                'tillar': tillar,
                'old_data': request.POST
            })
        except Exception as e:
            messages.error(request, f"Xatolik: {str(e)}")
            tillar = Tila.objects.all()
            return render(request, 'form/user_register.html', {
                'tillar': tillar,
                'old_data': request.POST
            })

    # GET so'rovi
    tillar = Tila.objects.all()
    return render(request, 'form/user_register.html', {
        'tillar': tillar
    })
from django.contrib.auth.hashers import make_password, check_password
from django.contrib.auth import authenticate, login
from django.shortcuts import render, redirect
from django.contrib import messages

from django.contrib.auth import get_user_model
from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth import authenticate, login


def user_login(request):
    if request.session.get('is_logged_in'):
        return redirect('home')

    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        if not username or not password:
            messages.error(request, "Username va parolni kiriting!")
            return render(request, 'login/user_login.html')

        try:
            from .models import User as CustomUser
            from django.contrib.auth.hashers import check_password, make_password

            user = CustomUser.objects.get(username=username)

            # Hash tekshiruvi
            if check_password(password, user.password):
                request.session['user_id'] = user.id
                request.session['username'] = user.username
                request.session['user_name'] = user.name
                request.session['role_name'] = 'user'
                request.session['is_logged_in'] = True
                messages.success(request, f"Xush kelibsiz, {user.name}!")
                return redirect('home')

            # Eski hash qilinmagan parollar uchun
            elif password == user.password:
                user.password = make_password(password)
                user.save()
                request.session['user_id'] = user.id
                request.session['username'] = user.username
                request.session['user_name'] = user.name
                request.session['role_name'] = 'user'
                request.session['is_logged_in'] = True
                messages.success(request, f"Xush kelibsiz, {user.name}!")
                return redirect('home')

            else:
                messages.error(request, "Parol noto'g'ri!")

        except CustomUser.DoesNotExist:
            messages.error(request, "Bunday foydalanuvchi topilmadi!")

    return render(request, 'login/user_login.html')


# ==================== TEACHER LOGIN VIEW ====================
def teacher_login(request):
    # Agar allaqachon login qilgan bo'lsa


    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        if not username or not password:
            messages.error(request, "Username va parolni kiriting!")
            return render(request, 'login/teacher_login.html')

        try:
            teacher = Teacher.objects.get(username=username)

            if teacher.password==password:
                # Session ma'lumotlarini tozalash
                request.session.flush()

                # Yangi session ma'lumotlari
                request.session['user_id'] = teacher.id
                request.session['username'] = teacher.username
                request.session['user_name'] = teacher.name
                request.session['role_name'] = 'teacher'
                request.session['is_logged_in'] = True

                messages.success(request, f"Xush kelibsiz, {teacher.name}!")
                print(teacher.name)
                print(type(request.session['role_name']))
                print(request.session['role_name'])
                return redirect('home')
            else:
                messages.error(request, "Parol noto'g'ri!")

        except Teacher.DoesNotExist:
            messages.error(request, "Bunday o'qituvchi topilmadi!")

    # GET so'rovi yoki xatolik
    return render(request, 'login/teacher_login.html')


# ==================== TEACHER DASHBOARD VIEW ====================
def teacher_dashboard(request):
    # Login tekshiruvi
    if not request.session.get('is_logged_in') or request.session.get('role_name') != 'teacher':
        messages.error(request, "Iltimos, avval tizimga kiring!")
        return redirect('teacher_login')

    teacher_id = request.session.get('teacher_id')

    try:
        teacher = Teacher.objects.get(id=teacher_id)
        context = {
            'teacher': teacher,
            'username': request.session.get('username'),
            'user_name': request.session.get('user_name'),
            'is_logged_in': True,
            'role': 'teacher',
        }
        return render(request, 'dashboard/teacher_dashboard.html', context)
    except Teacher.DoesNotExist:
        messages.error(request, "O'qituvchi topilmadi!")
        return redirect('teacher_login')


# ==================== PROFILE VIEW ====================
from .models import Answered_question
def profile(request):
    # Login tekshiruvi
    if not request.session.get('is_logged_in'):
        messages.error(request, "Iltimos, avval tizimga kiring!")
        return redirect('home')

    role = request.session.get('role_name')
    user_id = request.session.get('user_id')

    if role == "teacher":
        try:
            teacher = Teacher.objects.get(id=user_id)
            return render(request, 'profile/teacher.html', {
                'profile': teacher,
                'role': role,
                'user_id': user_id,
                'user_name': teacher.name,
                'username': teacher.username,
            })
        except Teacher.DoesNotExist:
            messages.error(request, "O'qituvchi topilmadi!")
            return redirect('teacher_login')


    elif role == "user":

        try:

            user = User.objects.get(id=user_id)

            answered_questions = Answered_question.objects.filter(user=user)

            ball = 0

            for question in answered_questions:
                ball = ball + question.current_ball

            return render(request, 'profile/user.html', {

                'profile': user,

                'role': role,

                'user_id': user_id,

                'user_name': user.name,

                'username': user.username,

                'ball': ball,

                'answered_questions': answered_questions,

            })

        except User.DoesNotExist:

            messages.error(request, "Foydalanuvchi topilmadi!")

            return redirect('LoginUser')

    else:

        messages.warning(request, "Rol aniqlanmadi!")

        return redirect('home')


# ==================== LOGOUT VIEW ====================
def logout(request):
    # Sessionni tozalash
    request.session.flush()

    # Muvaffaqiyatli xabar
    messages.success(request, "Siz muvaffaqiyatli tizimdan chiqdingiz!")

    # Bosh sahifaga yo'naltirish
    return redirect('home')


from django.contrib.auth.hashers import make_password
from django.shortcuts import redirect, render
from django.contrib import messages


def edituser(request):
    role = request.session.get('role_name')
    user_id = request.session.get('user_id')

    if role == "user":
        user = User.objects.get(id=user_id)
        languages = Tila.objects.all()  # O'zgaruvchi nomi 'language' emas, 'languages'

        if request.method == "POST":
            # Matn maydonlari
            username = request.POST.get('username')
            password = request.POST.get('password')
            email = request.POST.get('email')
            name = request.POST.get('name')
            language_id = request.POST.get('language')

            # 1. Rasmni to'g'ri saqlash
            if request.FILES.get('image'):
                user.image = request.FILES['image']  # To'g'ridan-to'g'ri fayl obyekti
            else:
                # Agar yangi rasm yuklanmasa, eski rasmni o'zgartirmaymiz
                pass  # Hech narsa qilma

            # 2. Boshqa maydonlarni yangilash
            user.username = username
            user.email = email
            user.name = name

            # 3. Parolni hash qilish
            if password:  # Agar parol o'zgartirilgan bo'lsa
                user.password=password # yoki make_password(password)

            # 4. ManyToManyField (language) ni yangilash
            if language_id:
                language_obj = Tila.objects.get(id=language_id)
                user.language=language_obj # ManyToMany uchun

            # 5. Saqlash
            user.save()

            messages.success(request, "Ma'lumotlar muvaffaqiyatli yangilandi!")
            return redirect('profile')

        # GET so'rovi uchun
        context = {
            'user': user,
            'languages': languages,
        }
        return render(request, 'editprofile/user.html', context)

    else:
        return redirect('home')  # Agar role user bo'lmasa




        return render(request, 'editprofile/user.html', {
            'user': user,
            'languages':language
        })

def GeneralCategoryDetail(request ,slug):
    category=GeneralCategory.objects.get(slug=slug)
    category.views=category.views+1
    category.save()
    context = {
        'category': category,

    }
    return render(request, 'detail/general_category.html', context)

def SubCategoryDetail(request ,slug):
    category=SubCategorie.objects.get(slug=slug)
    category.views = category.views + 1
    category.save()
    context = {
        'category': category,
    }
    return render(request, 'detail/sub_category.html', context)

# views.py
from .models import LanguageCategory as LanguageCategoryModel  # Alias bilan import


# views.py
from .models import LanguageCategory

def language_category_detail(request, slug):  # Nomni o'zgartirdik
    category = LanguageCategory.objects.get(slug=slug)
    category.views = category.views + 1
    category.save()
    context = {
        'category': category
    }
    return render(request, 'detail/language_category.html', context)

from .models import Course as CourseModel  # Alias bilan import

def Courseview(request, slug):
    course=CourseModel.objects.get(slug=slug)
    course.views = course.views + 1
    course.save()
    context = {
        'course': course,
    }
    return render(request, 'detail/course.html', context)
from .models import *
def addcourse(request):
    role = request.session.get('role_name')
    name=request.session.get('user_name')
    category=LanguageCategory.objects.all()
    if role == "teacher":
        teacher = Teacher.objects.get(name=name)
        if request.method == "POST":
            name = request.POST.get('name')
            description = request.POST.get('description')
            image = request.FILES.get('image')
            category_id = request.POST.get('category')
            category=LanguageCategory.objects.get(id=category_id)
            Course.objects.create(
                name=name,
                description=description,
                image=image,
                teacher=teacher,
                category=category
            )
            return redirect('profile')



        return render(request, 'form/addcourse.html', {
            'profile': teacher,
            'categories':category
        })


def editteacher(request):
    role = request.session.get('role_name')
    user_id = request.session.get('user_id')

    if role == "teacher":
        user = Teacher.objects.get(id=user_id)  # Teacher model ishlatiladi
        languages = Tila.objects.all()
        skills = Skill.objects.all()  # Skill ham qo'shildi

        if request.method == "POST":
            # Matn maydonlari
            username = request.POST.get('username')
            password = request.POST.get('password')
            email = request.POST.get('email')
            name = request.POST.get('name')

            # ManyToMany uchun (checkbox orqali)
            language_ids = request.POST.getlist('language')  # getlist() - bir nechta qiymat uchun
            skill_ids = request.POST.getlist('skill')

            # 1. Rasmni yangilash
            if request.FILES.get('image'):
                user.image = request.FILES['image']
            # Agar rasm yuklanmasa, eski rasm qoladi

            # 2. Boshqa maydonlarni yangilash
            user.username = username
            user.email = email
            user.name = name

            # 3. Parolni yangilash (agar kiritilgan bo'lsa)
            if password:  # Parol o'zgartirilsa
                from django.contrib.auth.hashers import make_password
                user.password = make_password(password)  # Hash qilish MUHIM!

            # 4. ManyToManyField larni yangilash
            if language_ids:
                user.language.set(language_ids)  # set() - ManyToMany uchun to'g'ri usul
            else:
                user.language.clear()  # Agar hech narsa tanlanmasa

            if skill_ids:
                user.skill.set(skill_ids)
            else:
                user.skill.clear()

            # 5. Saqlash
            user.save()

            # Sessiondagi foydalanuvchi ma'lumotlarini yangilash (agar kerak bo'lsa)
            request.session['username'] = username
            request.session['email'] = email

            messages.success(request, "Ma'lumotlar muvaffaqiyatli yangilandi!")
            return redirect('profile')  # 'profile' URL nomiga moslab o'zgartiring

        # GET so'rovi uchun - joriy qiymatlarni ko'rsatish
        context = {
            'user': user,
            'languages': languages,
            'skills': skills,
            'selected_languages': user.language.all(),  # Tanlangan tillar
            'selected_skills': user.skill.all(),  # Tanlangan skillar
        }
        return render(request, 'editprofile/teacher.html', context)

    else:
        return redirect('home')

def LessonDetail(request, slug):
    lesson=Lesson.objects.get(slug=slug)
    lesson.views = lesson.views + 1
    lesson.save()
    context = {
        'lesson': lesson,
    }
    return render(request, 'detail/lesson.html', context)


def EditCourse(request, slug):
    # 1. Kursni topish
    try:
        course = Course.objects.get(slug=slug)
    except Course.DoesNotExist:
        messages.error(request, 'Course not found!')
        return redirect('profile')

    # 2. Sessiyadan ma'lumotlarni olish
    role = request.session.get('role_name')
    user_id = request.session.get('user_id')

    # 3. Barcha kategoriyalarni olish (dropdown uchun)
    language_categories = LanguageCategory.objects.all()

    # 4. Faqat teacher ruxsati
    if role == "teacher":
        try:
            teacher = Teacher.objects.get(id=user_id)
        except Teacher.DoesNotExist:
            messages.error(request, 'Teacher profile not found!')
            return redirect('login')

        # 5. Kurs teacherga tegishlimi tekshirish
        if course.teacher_id != teacher.id:
            messages.error(request, 'You can only edit your own courses!')
            return redirect('profile')

        # 6. POST so'rovi - malumotlarni saqlash
        if request.method == "POST":
            # Malumotlarni olish
            name = request.POST.get('name')
            description = request.POST.get('description')
            image = request.FILES.get('image')
            category_id = request.POST.get('category')  # Bu string: '1'

            # Validatsiya
            errors = []
            if not name or len(name.strip()) < 3:
                errors.append('Course name must be at least 3 characters')
            if not category_id:
                errors.append('Please select a category')

            if errors:
                for error in errors:
                    messages.error(request, error)
            else:
                # MUHIM: Kategoriya OBYEKTINI olish
                try:
                    # String ni integerga o'tkazamiz va obyektni olamiz
                    category = LanguageCategory.objects.get(id=int(category_id))
                except (LanguageCategory.DoesNotExist, ValueError):
                    messages.error(request, 'Category not found!')
                    return render(request, 'form/editcourse.html', {
                        'course': course,
                        'teacher': teacher,
                        'language_category': language_categories
                    })

                # Kurs malumotlarini yangilash
                course.name = name
                course.description = description
                course.category = category  # ✅ Endi to'g'ri: obyekt!

                # Rasm yangilangan bo'lsa
                if image:
                    # Eski rasmni o'chirish (agar xohlasangiz)
                    if course.image:
                        import os
                        if os.path.isfile(course.image.path):
                            os.remove(course.image.path)
                    course.image = image

                course.save()
                messages.success(request, f'Course "{course.name}" successfully updated!')
                return redirect('profile')

        # 7. GET so'rovi - formani ko'rsatish
        return render(request, 'form/editcourse.html', {
            'course': course,
            'teacher': teacher,
            'language_category': language_categories,
            'selected_category_id': course.category.id if course.category else None
        })

    # 8. Teacher emas
    else:
        messages.warning(request, 'You must be a teacher to edit courses!')
        return redirect('home')


def AddLesson(request):
    teacher_id = request.session.get('user_id')
    teacher = Teacher.objects.get(id=teacher_id)
    courses = Course.objects.filter(teacher=teacher)

    if request.method == "POST":
        # Get form data
        name = request.POST.get('name')
        description = request.POST.get('description')
        image1 = request.FILES.get('image1')
        image2 = request.FILES.get('image2')
        image3 = request.FILES.get('image3')
        image4 = request.FILES.get('image4')
        image5 = request.FILES.get('image5')
        course_id = request.POST.get('course_id')  # Which course this lesson belongs to
        video = request.FILES.get('video')  # You had video in your POST data

        # Get the existing course
        course = Course.objects.get(id=course_id)

        # Create a LESSON, not a Course
        lesson = Lesson.objects.create(
            course=course,  # Foreign key to the course
            teacher=teacher,  # If Lesson has teacher field
            name=name,
            description=description,
            image1=image1,
            image2=image2,
            image3=image3,
            image4=image4,
            image5=image5,
            video=video,  # Add the video file
            # category_id=category_id  # Only if Lesson has category
        )

        return redirect('profile')

    # For GET request, show the form with courses
    context = {
        'courses': courses
    }
    return render(request, 'form/addlesson.html', context)
from .models import Lesson
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages


def EditLesson(request, id):
    lesson = get_object_or_404(Lesson, id=id)
    teacher = get_object_or_404(Teacher, id=request.session.get('user_id'))
    courses = Course.objects.filter(teacher=teacher)

    if request.method == "POST":
        print("POST data:", request.POST)  # Debug

        # Change this line - use 'course' not 'course_id'
        course_id = request.POST.get('course')  # <-- FIXED HERE

        print(f"Course ID from POST: {course_id}")
        print(f"All course IDs in DB: {list(Course.objects.values_list('id', flat=True))}")

        # Now this will work because course_id will be '1'
        course = Course.objects.get(id=course_id)

        # Update lesson fields
        lesson.name = request.POST.get('name')
        lesson.description = request.POST.get('description')
        lesson.course = course

        # Update files only if new ones are uploaded
        if request.FILES.get('image1'):
            lesson.image1 = request.FILES.get('image1')
        if request.FILES.get('image2'):
            lesson.image2 = request.FILES.get('image2')
        if request.FILES.get('image3'):
            lesson.image3 = request.FILES.get('image3')
        if request.FILES.get('image4'):
            lesson.image4 = request.FILES.get('image4')
        if request.FILES.get('image5'):
            lesson.image5 = request.FILES.get('image5')
        if request.FILES.get('video'):
            lesson.video = request.FILES.get('video')

        lesson.save()

        return redirect('profile')

    return render(request, 'form/editlesson.html', {
        'lesson': lesson,
        'courses': courses
    })

def AddQuestion(request):
    teacher = get_object_or_404(Teacher, id=request.session.get('user_id'))
    if request.method == "POST":
        name = request.POST.get('name')
        question=request.POST.get('question')
        image=request.FILES.get('image')
        answer1=request.POST.get('answer1')
        answer2=request.POST.get('answer2')
        answer3=request.POST.get('answer3')
        answer4=request.POST.get('answer4')
        current_answer=request.POST.get('current_answer')
        current_int=int(current_answer)
        ball=request.POST.get('ball')
        Question.objects.create(
            teacher=teacher,
            name=name,
            question=question,
            image=image,
            answer1=answer1,
            answer2=answer2,
            answer3=answer3,
            answer4=answer4,
            current_answer=current_int,
            ball=ball,
        )
        return redirect('profile')

    return render(request, 'form/addquestion.html', {})





def test_detail(request, slug):
    """Test haqida ma'lumot va boshlash tugmasi"""
    test = get_object_or_404(Test, slug=slug, status=True)
    role=request.session.get('role_name')

    # Testni ko'rishlar sonini oshirish
    test.views += 1
    test.save()

    context = {
        'test': test,
        'questions_count': test.questions.count(),
        'role':role
    }
    return render(request, 'test_detail.html', context)


from django.contrib.auth import get_user_model


User = get_user_model()  # Custom User model bo'lsa ishlatiladi


from .models import *


from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils.text import slugify
from datetime import datetime
import time

from .models import Test, Answered_question




from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.utils.text import slugify
from datetime import datetime
import time

from .models import Test, Answered_question, User as CustomUser


def take_test(request, slug):
    """Testni topshirish sahifasi"""

    # ==================== LOGIN TEKSHIRUVI ====================
    user_id = request.session.get('user_id')
    role = request.session.get('role_name')

    if not user_id or not request.session.get('is_logged_in'):
        messages.error(request, "Testni topshirish uchun avval tizimga kiring!")
        return redirect('user_login')

    if role != 'user':
        messages.error(request, "Faqat foydalanuvchilar test topshira oladi!")
        return redirect('home')

    # ==================== CUSTOM USER OLISH ====================
    try:
        current_user = CustomUser.objects.get(id=user_id)
    except CustomUser.DoesNotExist:
        messages.error(request, "Foydalanuvchi topilmadi. Qayta kiring!")
        request.session.flush()
        return redirect('user_login')

    # ==================== TEST VA SAVOLLAR ====================
    test = get_object_or_404(Test, slug=slug, status=True)
    questions = test.questions.all()

    if not questions.exists():
        messages.error(request, "Bu testda hali savollar mavjud emas!")
        return redirect('test_detail', slug=slug)

    # ==================== POST - JAVOBLARNI TEKSHIRISH ====================
    if request.method == 'POST':
        total_questions = questions.count()
        correct_answers = 0
        user_answers = {}

        for question in questions:
            answer_key = f'question_{question.id}'
            user_answer = request.POST.get(answer_key)
            user_answers[str(question.id)] = user_answer

            if user_answer:
                try:
                    if int(user_answer) == question.current_answer:
                        correct_answers += 1
                except (ValueError, TypeError):
                    pass

        # Ball hisoblash
        if total_questions > 0:
            percentage = (correct_answers / total_questions) * 100
            ball = int(percentage)
        else:
            ball = 0

        # Sessionda saqlash (natija sahifasi uchun)
        request.session['test_result'] = {
            'test_id': test.id,
            'test_name': test.name,
            'total_questions': total_questions,
            'correct_answers': correct_answers,
            'ball': ball,
            'user_answers': user_answers,
            'timestamp': datetime.now().isoformat(),
        }

        # Natijani bazaga saqlash
        try:
            base_slug = slugify(f"{test.name}-{current_user.id}-{int(time.time())}")

            if len(base_slug) > 190:
                base_slug = base_slug[:190]

            final_slug = base_slug
            counter = 1
            while Answered_question.objects.filter(slug=final_slug).exists():
                final_slug = f"{base_slug}-{counter}"
                counter += 1

            Answered_question.objects.create(
                name=test.name,
                slug=final_slug,
                user=current_user,
                current_ball=ball,
            )

            messages.success(request, f"✅ Test yakunlandi! Siz {ball}% to'pladingiz.")

        except Exception as e:
            messages.warning(
                request,
                f"⚠️ Test yakunlandi, lekin natija saqlanmadi ({str(e)}). "
                f"Siz {ball}% to'pladingiz."
            )

        return redirect('test_result', slug=slug)

    # ==================== GET - SAHIFANI KO'RSATISH ====================
    context = {
        'test': test,
        'questions': questions,
        'total_questions': questions.count(),
        'current_user': current_user,
    }
    return render(request, 'take_test.html', context)

def test_result(request, slug):
    """Test natijasini ko'rsatish"""
    test = get_object_or_404(Test, slug=slug)

    # Sessiondan natijalarni olish
    test_result = request.session.get('test_result')

    if not test_result or test_result['test_id'] != test.id:
        messages.warning(request, "Avval testni topshiring!")
        return redirect('take_test', slug=slug)

    # Qo'shimcha ma'lumotlarni olish
    questions = test.questions.all()
    questions_with_answers = []

    for question in questions:
        user_answer_value = test_result['user_answers'].get(str(question.id))

        # Javob matnini olish
        answers = {
            1: question.answer1,
            2: question.answer2,
            3: question.answer3,
            4: question.answer4,
        }

        is_correct = (user_answer_value and int(user_answer_value) == question.current_answer)

        questions_with_answers.append({
            'question': question,
            'user_answer': user_answer_value,
            'user_answer_text': answers.get(int(user_answer_value)) if user_answer_value else "Javob berilmagan",
            'correct_answer': question.current_answer,
            'correct_answer_text': answers[question.current_answer],
            'is_correct': is_correct,
        })

    context = {
        'test': test,
        'result': test_result,
        'questions_with_answers': questions_with_answers,
    }

    return render(request, 'test_result.html', context)


# Admin uchun qo'shimcha view (agar kerak bo'lsa)
def my_results(request):
    """Foydalanuvchining barcha natijalarini ko'rsatish"""
    results = Answered_question.objects.filter(user=request.user).order_by('-created_at')

    context = {
        'results': results,
    }
    return render(request, 'my_results.html', context)