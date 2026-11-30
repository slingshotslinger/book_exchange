from django import forms

from .models import Book, BorrowRequest


class BookForm(forms.ModelForm):
    """Form for creating and updating book listings with client & server validation."""

    class Meta:
        model = Book
        fields = (
            'title',
            'author',
            'isbn',
            'edition',
            'copy_count',
            'category',
            'availability_status',
            'description',
        )
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control', 'minlength': 2, 'placeholder': 'e.g., Designing Data-Intensive Applications'}),
            'author': forms.TextInput(attrs={'class': 'form-control', 'minlength': 2, 'placeholder': 'Martin Kleppmann'}),
            'isbn': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '978-1449373320 or 0131103628'}),
            'edition': forms.NumberInput(attrs={'class': 'form-control', 'min': 1, 'max': 50}),
            'copy_count': forms.NumberInput(attrs={'class': 'form-control', 'min': 1, 'max': 50}),
            'category': forms.Select(attrs={'class': 'form-control'}),
            'availability_status': forms.Select(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Condition, notes, or swap preferences...'}),
        }


class BookAvailabilityForm(forms.ModelForm):
    """Focused form for updating a book's availability status."""

    class Meta:
        model = Book
        fields = ('availability_status',)
        widgets = {
            'availability_status': forms.Select(attrs={'class': 'form-control'}),
        }


class BorrowRequestForm(forms.ModelForm):
    """Form for submitting a validated book borrowing/exchange inquiry."""

    class Meta:
        model = BorrowRequest
        fields = (
            'requester_email',
            'requested_copies',
            'borrow_date',
            'return_date',
            'message',
        )
        widgets = {
            'requester_email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'yourname@housing.edu'}),
            'requested_copies': forms.NumberInput(attrs={'class': 'form-control', 'min': 1, 'max': 50}),
            'borrow_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'return_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'message': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'minlength': 10, 'placeholder': 'Mention preferred pickup time or swap offer...'}),
        }
