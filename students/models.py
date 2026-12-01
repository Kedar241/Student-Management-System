
from django.db import models
from django.db.models import Sum



class Student(models.Model):
    full_name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    phone_number = models.CharField(max_length=15, unique=True)
    date_of_birth = models.DateField(blank=True, null=True)
    address = models.TextField(blank=True, null=True)
    enrollment_date = models.DateField(auto_now_add=True)

    def __str__(self):
        return self.full_name

    @property
    def overall_percentage(self):
        result_totals = self.results.aggregate(
            obtained=Sum('marks_obtained'),
            total=Sum('total_marks')
        )

        obtained = result_totals['obtained'] or 0
        total = result_totals['total'] or 0

        if total > 0:
            return round((obtained / total) * 100, 2)

        return None

    @property
    def total_attendance(self):
        return self.attendance_records.count()

    @property
    def attendance_percentage(self):
        total = self.attendance_records.count()

        if total == 0:
            return 0

        attended = self.attendance_records.filter(
            status__in=['Present', 'Late']
        ).count()

        return round((attended / total) * 100, 2)


# Teacher model
class Teacher(models.Model):
    full_name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    phone_number = models.CharField(max_length=15, blank=True)
    specialization = models.CharField(max_length=100, blank=True)
    hire_date = models.DateField(blank=True, null=True)
    
    def __str__(self):
        return self.full_name
    

# Course model
class Course(models.Model):
    course_name = models.CharField(max_length=100)
    course_code = models.CharField(max_length=10, unique=True)
    description = models.TextField(blank=True)
    duration = models.CharField(max_length=50)
    teacher = models.ForeignKey(
        Teacher,
        on_delete=models.SET_NULL,
        null=True,
        related_name='courses'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return self.course_name
    
    
# Attendance model

class Attendance(models.Model):
    
    STATUS_CHOICES = [
        ('Present', 'Present'),
        ('Absent', 'Absent'),
        ('Late', 'Late'),
    ]
    
    student = models.ForeignKey(
        Student,
        on_delete=models.CASCADE,
        related_name='attendance_records'
    )
    
    course = models.ForeignKey(
        Course,
        on_delete=models.CASCADE,
        related_name='attendance_records'
    )
    
    date = models.DateField()
    
    status = models.CharField(
        max_length=10,
        choices=STATUS_CHOICES
    )
    
    remarks = models.TextField(blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ('student', 'course', 'date')
        def __str__(self):
            return f"{self.student.full_name} - {self.course.course_name} - {self.status}"

# Result Model
class Result(models.Model):

    student = models.ForeignKey(
        Student,
        on_delete=models.CASCADE,
        related_name='results'
    )

    course = models.ForeignKey(
        Course,
        on_delete=models.CASCADE,
        related_name='results'
    )

    exam_name = models.CharField(max_length=100)

    marks_obtained = models.PositiveIntegerField()

    total_marks = models.PositiveIntegerField()

    exam_date = models.DateField()

    remarks = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('student', 'course', 'exam_name')

    def __str__(self):
        return f"{self.student.full_name} - {self.course.course_name} - {self.exam_name}"

    def percentage(self):
        if self.total_marks > 0:
            return (self.marks_obtained / self.total_marks) * 100
        return 0
