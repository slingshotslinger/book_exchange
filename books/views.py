from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import EmptyPage, PageNotAnInteger, Paginator
from django.db.models import Q
from django.http import HttpResponseForbidden
from django.shortcuts import get_object_or_404, redirect, render

from .forms import BookAvailabilityForm, BookForm, BorrowRequestForm
from .models import Book, BorrowRequest


def _paginate_queryset(request, queryset, per_page=5):
    """Paginate queryset safely, handling invalid and out-of-range page numbers."""
    paginator = Paginator(queryset, per_page)
    page_number = request.GET.get('page', 1)
    try:
        page_obj = paginator.page(page_number)
    except PageNotAnInteger:
        page_obj = paginator.page(1)
    except EmptyPage:
        page_obj = paginator.page(paginator.num_pages)
    return page_obj


def book_list(request):
    """Display paginated book catalog with optional search and status filter."""
    query = request.GET.get('q', '').strip()
    status_filter = request.GET.get('status', '').strip()

    books = Book.objects.select_related('owner', 'owner__profile').all()
    if query:
        books = books.filter(
            Q(title__icontains=query)
            | Q(author__icontains=query)
            | Q(isbn__icontains=query)
        )
    if status_filter and status_filter in dict(Book.AVAILABILITY_CHOICES):
        books = books.filter(availability_status=status_filter)

    page_obj = _paginate_queryset(request, books, per_page=5)

    return render(
        request,
        'books/book_list.html',
        {
            'page_obj': page_obj,
            'query': query,
            'status_filter': status_filter,
            'availability_choices': Book.AVAILABILITY_CHOICES,
            'total_count': books.count(),
        },
    )


def book_detail(request, pk):
    """View book details and handle validated borrowing/exchange inquiry."""
    book = get_object_or_404(Book.objects.select_related('owner', 'owner__profile'), pk=pk)
    borrow_form = None
    existing_requests = book.borrow_requests.select_related('requester').all()

    if request.user.is_authenticated and request.user != book.owner:
        if request.method == 'POST':
            borrow_form = BorrowRequestForm(request.POST)
            borrow_form.instance.book = book
            borrow_form.instance.requester = request.user
            if borrow_form.is_valid():
                borrow_form.save()
                messages.success(request, f'Borrow request sent to {book.owner.username}.')
                return redirect('books:book_detail', pk=book.pk)
        else:
            borrow_form = BorrowRequestForm(initial={'requester_email': request.user.email})

    return render(
        request,
        'books/book_detail.html',
        {
            'book': book,
            'borrow_form': borrow_form,
            'existing_requests': existing_requests,
        },
    )


@login_required
def book_create(request):
    """Create a new book listing owned by the authenticated user."""
    if request.method == 'POST':
        form = BookForm(request.POST)
        if form.is_valid():
            book = form.save(commit=False)
            book.owner = request.user
            book.save()
            messages.success(request, f'Book "{book.title}" listed successfully.')
            return redirect('books:book_detail', pk=book.pk)
    else:
        form = BookForm()

    return render(
        request,
        'books/book_form.html',
        {'form': form, 'page_title': 'List a New Book', 'submit_label': 'Publish Listing'},
    )


@login_required
def book_update(request, pk):
    """Update a book listing, enforcing strict owner-only permission."""
    book = get_object_or_404(Book, pk=pk)
    if book.owner != request.user:
        return HttpResponseForbidden("You do not have permission to edit another user's book listing.")

    if request.method == 'POST':
        form = BookForm(request.POST, instance=book)
        if form.is_valid():
            form.save()
            messages.success(request, f'Listing "{book.title}" updated successfully.')
            return redirect('books:book_detail', pk=book.pk)
    else:
        form = BookForm(instance=book)

    return render(
        request,
        'books/book_form.html',
        {
            'form': form,
            'book': book,
            'page_title': f'Edit: {book.title}',
            'submit_label': 'Update Listing',
        },
    )


@login_required
def book_update_availability(request, pk):
    """Update only availability status of a book listing (owner-only)."""
    book = get_object_or_404(Book, pk=pk)
    if book.owner != request.user:
        return HttpResponseForbidden("You do not have permission to update another user's book availability.")

    if request.method == 'POST':
        form = BookAvailabilityForm(request.POST, instance=book)
        if form.is_valid():
            form.save()
            messages.success(request, f'Availability updated to "{book.get_availability_status_display()}".')
    return redirect('books:book_detail', pk=book.pk)


@login_required
def book_delete(request, pk):
    """Delete a book listing, enforcing strict owner-only permission."""
    book = get_object_or_404(Book, pk=pk)
    if book.owner != request.user:
        return HttpResponseForbidden("You do not have permission to delete another user's book listing.")

    if request.method == 'POST':
        title = book.title
        book.delete()
        messages.success(request, f'Book listing "{title}" has been deleted.')
        return redirect('books:book_list')

    return render(request, 'books/book_confirm_delete.html', {'book': book})


@login_required
def my_requests(request):
    """View borrowing requests submitted by or received by the current user."""
    sent = BorrowRequest.objects.filter(requester=request.user).select_related('book', 'book__owner')
    received = BorrowRequest.objects.filter(book__owner=request.user).select_related('book', 'requester')
    return render(request, 'books/my_requests.html', {'sent': sent, 'received': received})
