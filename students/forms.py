
from django import forms
from .models import Student, Teacher, Course, Attendance, Result


# Student Form
class StudentForm(forms.ModelForm):
    class Meta:
        model = Student
        fields = [
            'full_name',
            'email',
            'phone_number',
            'date_of_birth',
            'address',
        ]


# Teacher Form
class TeacherForm(forms.ModelForm):
    class Meta:
        model = Teacher

        fields = [
            'full_name',
            'email',
            'phone_number',
            'specialization',
            'hire_date',
        ]

        widgets = {
            'hire_date': forms.DateInput(
                attrs={'type': 'date'}
            ),
        }
        

# Course Form
class CourseForm(forms.ModelForm):
    class Meta:
        model = Course
        fields = [
            'course_name',
            'course_code',
            'description',
            'duration',
            'teacher',
        ]
        

# Attendance Form
class AttendanceForm(forms.ModelForm):
    class Meta:
        model = Attendance
        fields = [
            'student',
            'course',
            'date',
            'status',
            'remarks',
        ]
        
        widgets = {
            'date': forms.DateInput(
                attrs={'type': 'date'}
            ),
        }

# Result Form
class ResultForm(forms.ModelForm):
    
    class Meta:
        model = Result
        
        fields = [
            'student',
            'course',
            'exam_name',
            'marks_obtained',
            'total_marks',
            'exam_date',
            'remarks',
        ]
        
        widgets = {
            'exam_date': forms.DateInput(
                attrs={'type': 'date'}
            ),
        }
        
    def clean(self):
        cleaned_data = super().clean()
        
        marks_obtained = cleaned_data.get('marks_obtained')
        total_marks = cleaned_data.get('total_marks')
        
        if total_marks is not None and total_marks <= 0:
            self.add_error(
                'total_marks',
                'Total marks must be greater than zero.'
            )
            
        if(
            marks_obtained is not None
            and total_marks is not None
            and marks_obtained > total_marks
        ):
            self.add_error(
                'marks_obtained',
                'Marks obtained cannot be greater than total marks.'
            )
            
        return cleaned_data