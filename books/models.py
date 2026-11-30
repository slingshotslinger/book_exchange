from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.utils import timezone

from .validators import validate_isbn


class Book(models.Model):
    """Academic book or study resource listed for lending or exchange."""

    STATUS_AVAILABLE = 'available'
    STATUS_RESERVED = 'reserved'
    STATUS_BORROWED = 'borrowed'

    AVAILABILITY_CHOICES = [
        (STATUS_AVAILABLE, 'Available'),
        (STATUS_RESERVED, 'Reserved'),
        (STATUS_BORROWED, 'Borrowed'),
    ]

    CATEGORY_TEXTBOOK = 'textbook'
    CATEGORY_REFERENCE = 'reference'
    CATEGORY_EXAM_GUIDE = 'exam_guide'
    CATEGORY_OTHER = 'other'

    CATEGORY_CHOICES = [
        (CATEGORY_TEXTBOOK, 'Textbook'),
        (CATEGORY_REFERENCE, 'Reference Manual'),
        (CATEGORY_EXAM_GUIDE, 'Exam Guide'),
        (CATEGORY_OTHER, 'Other Study Material'),
    ]

    title = models.CharField(max_length=200)
    author = models.CharField(max_length=150)
    isbn = models.CharField(max_length=17, validators=[validate_isbn])
    edition = models.PositiveIntegerField(
        default=1,
        validators=[MinValueValidator(1), MaxValueValidator(50)],
    )
    copy_count = models.PositiveIntegerField(
        default=1,
        validators=[MinValueValidator(1), MaxValueValidator(50)],
    )
    availability_status = models.CharField(
        max_length=20,
        choices=AVAILABILITY_CHOICES,
        default=STATUS_AVAILABLE,
    )
    category = models.CharField(
        max_length=20,
        choices=CATEGORY_CHOICES,
        default=CATEGORY_TEXTBOOK,
    )
    description = models.TextField(blank=True)
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name='books')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.title} by {self.author}'

    def clean(self):
        errors = {}
        if not self.title or len(self.title.strip()) < 2:
            errors['title'] = 'Book title must be at least 2 characters long.'
        if not self.author or len(self.author.strip()) < 2:
            errors['author'] = 'Author name must be at least 2 characters long.'
        if self.availability_status not in dict(self.AVAILABILITY_CHOICES):
            errors['availability_status'] = 'Invalid availability status.'
        if errors:
            raise ValidationError(errors)


class BorrowRequest(models.Model):
    """Borrowing or exchange inquiry submitted by a resident for a book listing."""

    STATUS_PENDING = 'pending'
    STATUS_APPROVED = 'approved'
    STATUS_DECLINED = 'declined'

    STATUS_CHOICES = [
        (STATUS_PENDING, 'Pending'),
        (STATUS_APPROVED, 'Approved'),
        (STATUS_DECLINED, 'Declined'),
    ]

    book = models.ForeignKey(Book, on_delete=models.CASCADE, related_name='borrow_requests')
    requester = models.ForeignKey(User, on_delete=models.CASCADE, related_name='borrow_requests')
    requester_email = models.EmailField()
    requested_copies = models.PositiveIntegerField(
        default=1,
        validators=[MinValueValidator(1), MaxValueValidator(50)],
    )
    borrow_date = models.DateField()
    return_date = models.DateField()
    message = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_PENDING)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.requester.username} -> {self.book.title}'

    def clean(self):
        errors = {}
        if self.borrow_date and self.borrow_date < timezone.localdate():
            errors['borrow_date'] = 'Borrow date cannot be in the past.'
        if self.borrow_date and self.return_date and self.return_date <= self.borrow_date:
            errors['return_date'] = 'Return date must be after borrow date.'
        if not self.message or len(self.message.strip()) < 10:
            errors['message'] = 'Inquiry message must be at least 10 characters long.'
        if self.book_id and self.requested_copies:
            if self.requested_copies > self.book.copy_count:
                errors['requested_copies'] = (
                    f'Requested copies cannot exceed available copies ({self.book.copy_count}).'
                )
        if errors:
            raise ValidationError(errors)
