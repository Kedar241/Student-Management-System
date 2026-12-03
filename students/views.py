import csv
from django.http import HttpResponse
from django.core.paginator import Paginator
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.db import models

from .models import Student, Teacher, Course, Attendance, Result
from .forms import StudentForm, TeacherForm, CourseForm, AttendanceForm, ResultForm


# HOME: Display dashboard
@login_required
def home(request):

    # Total records
    total_students = Student.objects.count()
    total_teachers = Teacher.objects.count()
    total_courses = Course.objects.count()
    total_attendance = Attendance.objects.count()
    total_results = Result.objects.count()

    # Calculate average result percentage
    average_percentage = 0

    if total_results > 0:
        average_percentage = sum(
            result.percentage()
            for result in Result.objects.all()
        ) / total_results

    # Get five recently enrolled students
    recent_students = Student.objects.order_by(
        '-enrollment_date'
    )[:5]

    # Get five most recent examination results
    recent_results = Result.objects.select_related(
        'student', 'course'
    ).order_by('-exam_date')[:5]

    context = {
        'total_students': total_students,
        'total_teachers': total_teachers,
        'total_courses': total_courses,
        'total_attendance': total_attendance,
        'total_results': total_results,
        'average_percentage': round(average_percentage, 2),
        'recent_students': recent_students,
        'recent_results': recent_results,
    }

    return render(request, 'students/home.html', context)




# READ: Display all students
@login_required
@login_required
def student_list(request):

    query = request.GET.get('search', '')

    students = Student.objects.all()

    if query:
        students = students.filter(
            models.Q(full_name__icontains=query) |
            models.Q(email__icontains=query) |
            models.Q(phone_number__icontains=query)
        )

    # Pagination
    paginator = Paginator(students, 10)

    page_number = request.GET.get('page')

    page_obj = paginator.get_page(page_number)

    return render(request, 'students/student_list.html', {
        'students': page_obj,
        'page_obj': page_obj,
        'search_query': query,
    })

# CREATE: Add a new student
@login_required
def student_create(request):

    if request.method == 'POST':
        form = StudentForm(request.POST)

        if form.is_valid():
            form.save()
            return redirect('student_list')

    else:
        form = StudentForm()

    return render(request, 'students/student_form.html', {
        'form': form,
        'title': 'Add Student'
    })


# UPDATE: Edit an existing student
@login_required
def student_update(request, pk):

    student = get_object_or_404(Student, pk=pk)

    if request.method == 'POST':
        form = StudentForm(request.POST, instance=student)

        if form.is_valid():
            form.save()
            return redirect('student_list')

    else:
        form = StudentForm(instance=student)

    return render(request, 'students/student_form.html', {
        'form': form,
        'title': 'Update Student'
    })


# STUDENT DETAILS
@login_required
def student_detail(request, pk):
    student = get_object_or_404(Student, pk=pk)

    results = student.results.select_related(
        'course'
    ).order_by('exam_date')
    
    # Attendance History
    attendance_records = student.attendance_records.select_related(
        'course'
    ).order_by('-date')

    # Attendance Statistics
    present_count = student.attendance_records.filter(
        status='Present'
    ).count()

    late_count = student.attendance_records.filter(
        status='Late'
    ).count()

    absent_count = student.attendance_records.filter(
        status='Absent'
    ).count()

    total_attendance = student.total_attendance

    context = {
        'student': student,
        'results': results,
        'attendance_records': attendance_records,
        'present_count': present_count,
        'late_count': late_count,
        'absent_count': absent_count,
        'total_attendance': total_attendance,
    }

    return render(
        request,
        'students/student_detail.html',
        context
    )

# DELETE: Remove a student
@login_required
def student_delete(request, pk):

    student = get_object_or_404(Student, pk=pk)

    if request.method == 'POST':
        student.delete()
        return redirect('student_list')

    return render(request, 'students/student_confirm_delete.html', {
        'student': student
    })


# USER REGISTRATION
def register(request):

    if request.method == 'POST':

        form = UserCreationForm(request.POST)

        if form.is_valid():
            form.save()
            return redirect('login')

    else:
        form = UserCreationForm()

    return render(request, 'registration/register.html', {
        'form': form
    })
    

# TEACHER: Display all teacher
@login_required
def teacher_list(request):
    teachers = Teacher.objects.all().order_by('full_name')
    
    return render(request, 'students/teacher_list.html', {
        'teachers': teachers
    })
    

# TEACHER: Add a new teacher
@login_required
def teacher_create(request):
    if request.method == 'POST':
        form = TeacherForm(request.POST)
        
        if form.is_valid():
            form.save()
            return redirect('teacher_list')
    else:
        form = TeacherForm()
        
        
    return render(request, 'students/teacher_form.html', {
        'form': form,
        'title': 'Add Teacher'
    })
    
    
# TEACHER: Update teacher details
@login_required
def teacher_update(request, pk):
    teacher = get_object_or_404(Teacher, pk=pk)
    
    if request.method == 'POST':
        form = TeacherForm(request.POST, instance=teacher)
        
        if form.is_valid():
            form.save()
            return redirect('teacher_list')
    else:
        form = TeacherForm(instance=teacher)
        
    return render(request, 'students/teacher_form.html', {
        'form': form,
        'title': 'Update Teacher'
    })


# TEACHER: Delete a teacher
@login_required
def teacher_delete(request, pk):
    teacher = get_object_or_404(Teacher, pk=pk)
    
    if request.method == 'POST':
        teacher.delete()
        return redirect('teacher_list')
    
    return render(request, 'students/teacher_confirm_delete.html', {
        'teacher': teacher
    })
    

# COURSE: Display all courses
@login_required
def course_list(request):
    courses = Course.objects.select_related('teacher').all().order_by('course_name')
    
    return render(request, 'students/course_list.html', {
        'courses': courses
    })
    
    
# COURSE: Add a new course
@login_required
def course_create(request):
    if request.method == 'POST':
        form = CourseForm(request.POST)
        
        if form.is_valid():
            form.save()
            return redirect('course_list')
    else:
        form = CourseForm()
        
    return render(request, 'students/course_form.html', {
        'form': form,
        'title': 'Add Course'
    })
    
# COURSE:Update course details
@login_required
def course_update(request, pk):
    course = get_object_or_404(Course, pk=pk)
    
    if request.method == 'POST':
        form = CourseForm(request.POST, instance=course)
        
        if form.is_valid():
            form.save()
            return redirect('course_list')
    else:
        form = CourseForm(instance=course)
        
    return render(request, 'students/course_form.html', {
        'form': form,
        'title': 'Update Course'
    })
    
# COURSE: Delete a course
@login_required
def course_delete(request, pk):
    course = get_object_or_404(Course, pk=pk)
    
    if request.method == 'POST':
        course.delete()
        return redirect('course_list')
    
    return render(request, 'students/course_confirm_delete.html', {
        'course': course
    })
    
# ATTENDANCE : Display all attendance records
@login_required
def attendance_list(request):
    
    attendances = Attendance.objects.select_related(
        'student', 'course'
    ).all().order_by('-date')
    
    return render(
        request,
        'students/attendance_list.html',
        {'attendances': attendances}
    )  
    
# ATTENDANCE : Marks new attendance
@login_required
def attendance_create(request):
    
    if request.method == 'POST':
        form = AttendanceForm(request.POST)
        
        if form.is_valid():
            form.save()
            return redirect('attendance_list')
        
    else:
        form = AttendanceForm()
        
    return render(
        request,
        'students/attendance_form.html',
        {
            'form': form,
            'title': 'Mark Attendance'
        }
    )  
    
# ATTENDANCE : Update attendance
@login_required
def attendance_update(request, pk):
    
    attendance = get_object_or_404(Attendance, pk=pk)
    
    if request.method == 'POST':
        form = AttendanceForm(request.POST, instance=attendance)
        
        if form.is_valid():
            form.save()
            return redirect('attendance_list')
        
    else:
        form = AttendanceForm(instance=attendance)
        
    return render(
        request,
        'students/attendance_form.html',
        {
            'form': form,
            'title': 'Update Attendance'
        }
    )
    
# ATTENDANCE : Delete attendance
@login_required
def attendance_delete(request, pk):
    
    attendance = get_object_or_404(Attendance, pk=pk)
    
    if request.method == 'POST':
        attendance.delete()
        return redirect('attendance_list')
    
    return render(
        request,
        'students/attendance_confirm_delete.html',
        {'attendance': attendance}
    )
    
# RESULT MANAGEMENT
# RESULT : Display all results
@login_required
def result_list(request):
    
    results = Result.objects.select_related(
        'student', 'course'
    ).all().order_by('-exam_date')
    
    return render(
        request,
        'students/result_list.html',
        {'results': results}
    )
    
# RESULT : ADD new result
@login_required
def result_create(request):
    
    if request.method == 'POST':
        form = ResultForm(request.POST)
        
        if form.is_valid():
            form.save()
            return redirect('result_list')
        
    else:
        form = ResultForm()
        
    return render(
        request,
        'students/result_form.html',
        {
            'form': form,
            'title': 'Add Student Result'
        }
    )
    
    
# RESULT : Update Result
@login_required
def result_update(request, pk):
    
    result = get_object_or_404(Result, pk=pk)
    
    if request.method == 'POST':
        form = ResultForm(request.POST, instance=result)
        
        if form.is_valid():
            form.save()
            return redirect('result_list')
        
    else:
        form = ResultForm(instance=result)
        
    return render(
        request,
        'students/result_form.html',
        {
            'form': form,
            'title': 'Update Student Result'
        }
    )
    
# RESULT : Delete Result
@login_required
def result_delete(request, pk):
    
    result = get_object_or_404(Result, pk=pk)
    
    if request.method == 'POST':
        result.delete()
        return redirect('result_list')
    
    return render(
        request,
        'students/result_confirm_delete.html',
        {'result': result}
    )
    
    
# EXPORT STUDENTS TO CSV
@login_required
def export_students(request):

    students = Student.objects.all().order_by('id')

    response = HttpResponse(
        content_type='text/csv'
    )

    response['Content-Disposition'] = (
        'attachment; filename="students.csv"'
    )

    writer = csv.writer(response)

    # CSV Column Headings
    writer.writerow([
        'Student ID',
        'Full Name',
        'Email',
        'Phone Number',
        'Date of Birth',
        'Address',
        'Enrollment Date',
    ])

    # Student Records
    for student in students:
        writer.writerow([
            student.id,
            student.full_name,
            student.email,
            student.phone_number,
            student.date_of_birth,
            student.address,
            student.enrollment_date,
        ])

    return response