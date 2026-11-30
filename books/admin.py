from django.contrib import admin

from .models import Book, BorrowRequest


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ('title', 'author', 'isbn', 'edition', 'copy_count', 'availability_status', 'owner')
    list_filter = ('availability_status', 'category')
    search_fields = ('title', 'author', 'isbn', 'owner__username')


@admin.register(BorrowRequest)
class BorrowRequestAdmin(admin.ModelAdmin):
    list_display = ('book', 'requester', 'requested_copies', 'borrow_date', 'return_date', 'status')
    list_filter = ('status',)
