from django.db import models
from django.utils import timezone
from django.utils.text import slugify
from datetime import timedelta


class Role(models.Model):
    id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=200)
    slug = models.SlugField(unique=True, blank=True)

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class Tila(models.Model):
    name = models.CharField(max_length=200)
    created_at = models.DateTimeField(auto_now_add=True)
    slug = models.SlugField(max_length=200, unique=True, blank=True)

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class Skill(models.Model):  # Kichik 's' dan katta 'S' ga o'zgartirildi (odat bo'yicha)
    name = models.CharField(max_length=200)
    created_at = models.DateTimeField(auto_now_add=True)
    slug = models.SlugField(max_length=200, unique=True, blank=True)
    image = models.ImageField(upload_to='skills/%Y/%m', blank=True, null=True)  # 'users' emas 'skills'

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class User(models.Model):
    name = models.CharField(max_length=200)
    created_at = models.DateTimeField(auto_now_add=True)
    slug = models.SlugField(max_length=200, unique=True, blank=True)
    image = models.ImageField(upload_to='users/', blank=True)
    username = models.CharField(max_length=200, unique=True)  # unique qo'shildi
    email = models.EmailField(max_length=200, unique=True)  # unique qo'shildi
    password=models.CharField(max_length=200)

    # ForeignKey - bitta til tanlash uchun
    language = models.ForeignKey(
        Tila,
        on_delete=models.CASCADE,
        related_name='users'  # ✅ O'ZGARTIRILDI: 'language' emas, 'users'
    )

    # Role uchun choices qo'shish tavsiya
    role=models.ForeignKey(
        Role,
        on_delete=models.CASCADE,
        related_name='users'
    ,default=2)


    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class Teacher(models.Model):
    name = models.CharField(max_length=200)
    created_at = models.DateTimeField(auto_now_add=True)
    slug = models.SlugField(max_length=200, unique=True, blank=True)
    image = models.ImageField(upload_to='teachers/%Y/%m', blank=True)
    username = models.CharField(max_length=200, unique=True)  # unique qo'shildi
    email = models.EmailField(max_length=200, unique=True)  # unique qo'shildi
    published = models.BooleanField(default=False)


    # ManyToManyField - ko'p til tanlash uchun
    language = models.ManyToManyField(
        Tila,
        related_name='teachers'  # ✅ O'ZGARTIRILDI: 'language' emas, 'teachers'
    )

    skill = models.ManyToManyField(
        Skill,
        related_name='teachers'  # ✅ O'ZGARTIRILDI: 'skill' emas, 'teachers'
    )
    role=models.ForeignKey(
        Role,
        on_delete=models.CASCADE,
        default=1
    )
    password= models.CharField(max_length=200)
    views = models.IntegerField(default=0)


    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name
class GeneralCategory(models.Model):
    name = models.CharField(max_length=200)
    created_at = models.DateTimeField(auto_now_add=True)
    slug = models.SlugField(max_length=200, unique=True, blank=True)
    image = models.ImageField(upload_to='general_categories/', blank=True)
    description=models.CharField(max_length=200)
    views = models.IntegerField(default=0)
    def __str__(self):
        return self.name

class SubCategorie(models.Model):
    name = models.CharField(max_length=200)
    image = models.ImageField(upload_to='sub_categories/', blank=True)
    description=models.CharField(max_length=200)
    slug = models.SlugField(max_length=200, unique=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    category=models.ForeignKey(
        GeneralCategory,
        on_delete=models.CASCADE,
        related_name='sub_categories',
        blank=True,
        null = True,
        default=1

    )
    views = models.IntegerField(default=0)
    def __str__(self):
        return self.name

class LanguageCategory(models.Model):
    name = models.CharField(max_length=200)
    created_at = models.DateTimeField(auto_now_add=True)
    slug = models.SlugField(max_length=200, unique=True, blank=True)
    image = models.ImageField(upload_to='language_categories/', blank=True)
    description=models.CharField(max_length=200)
    category=models.ForeignKey(
        SubCategorie,
        on_delete=models.CASCADE,
        default=1,
        null=True,
        blank=True,
        related_name='language_categories'
    )
    views = models.IntegerField(default=0)
    def __str__(self):
        return self.name
class Course(models.Model):
    name = models.CharField(max_length=200)
    slug = models.SlugField(max_length=200, unique=True, blank=True)
    image = models.ImageField(upload_to='courses/', blank=True)
    description=models.CharField(max_length=200)
    category=models.ForeignKey(
        LanguageCategory,
        on_delete=models.CASCADE,
        related_name='courses',
        default=1,
        null=True,
        blank=True,

    )
    teacher = models.ForeignKey(
        Teacher,
        on_delete=models.CASCADE,
        related_name='courses',
        default=1,
        null=True,
        blank=True,
    )
    created_at = models.DateTimeField(auto_now_add=True)
    published = models.BooleanField(default=False)
    views = models.IntegerField(default=0)

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)
    def __str__(self):
        return self.name

class Lesson(models.Model):
    name = models.CharField(max_length=200)
    slug = models.SlugField(max_length=200, unique=True, blank=True)
    description = models.CharField(max_length=200)
    course=models.ForeignKey(
        Course,
        on_delete=models.CASCADE,
        related_name='lessons',
        default=1,
    )
    teacher = models.ForeignKey(
        Teacher,
        on_delete=models.CASCADE,
        related_name='lessons',
    )
    created_at = models.DateTimeField(auto_now_add=True)
    published = models.BooleanField(default=False)
    image1 = models.ImageField(upload_to='lessons/%Y/%m', blank=True)
    image2 = models.ImageField(upload_to='lessons/%Y/%m', blank=True)
    image3 = models.ImageField(upload_to='lessons/%Y/%m', blank=True)
    image4 = models.ImageField(upload_to='lessons/%Y/%m', blank=True)
    image5 = models.ImageField(upload_to='lessons/%Y/%m', blank=True)
    video = models.FileField(upload_to='lessons/%Y/%m', blank=True)
    views=models.IntegerField(default=0)

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)
    def __str__(self):
        return self.name


class Question(models.Model):
    name = models.CharField(max_length=200)
    slug = models.SlugField(max_length=200, unique=True)
    question = models.TextField()
    image = models.ImageField(upload_to='questions/%Y/%m', blank=True)
    answer1 = models.CharField(max_length=200)
    answer2 = models.CharField(max_length=200)
    answer3 = models.CharField(max_length=200)
    answer4 = models.CharField(max_length=200)
    teacher = models.ForeignKey('Teacher', on_delete=models.CASCADE, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    # You need to define this properly - choose one of these options:

    # Option 1: Integer field for correct answer number
    current_answer = models.IntegerField(choices=[(1, 'Answer 1'), (2, 'Answer 2'), (3, 'Answer 3'), (4, 'Answer 4')],
                                         default=1)

    # OR Option 2: CharField for answer text
    # current_answer = models.CharField(max_length=200, default='')

    # OR Option 3: Just keep it simple
    # correct_answer = models.IntegerField(default=1)  # 1,2,3,4

    ball = models.IntegerField(default=0)
    status = models.BooleanField(default=True)
    def __str__(self):
        return self.name


class Test(models.Model):
    name = models.CharField(max_length=200)
    slug = models.SlugField(max_length=200, unique=True, blank=True)
    description = models.CharField(max_length=200)
    lesson = models.ForeignKey(  # Lesson emas, lesson (kichik harf)
        Lesson,
        on_delete=models.CASCADE,
        related_name='tests',  # 'questions' emas, 'tests'
    )
    questions = models.ManyToManyField(
        Question,
        related_name='tests',
        blank=True,
    )
    image = models.ImageField(upload_to='tests/%Y/%m', blank=True)  # tests papkasiga saqlansin
    teacher = models.ForeignKey(
        Teacher,
        on_delete=models.CASCADE,
        related_name='tests',
        null=True,
        blank=True,
    )
    views = models.IntegerField(default=0)
    status = models.BooleanField(default=True)

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)  # BU MUHIM - saqlash uchun

    def __str__(self):
        return self.name

class Answered_question(models.Model):
    name = models.CharField(max_length=200)
    slug = models.SlugField(max_length=200, unique=True, blank=True)
    user=models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='answered_questions',

    )
    current_ball=models.IntegerField(default=0)
    created_at=models.DateTimeField(auto_now_add=True)
