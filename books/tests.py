from datetime import timedelta

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import Book, BorrowRequest


class BookCRUDPermissionsAndPaginationTests(TestCase):
    def setUp(self):
        self.owner = User.objects.create_user('owner1', 'owner1@housing.edu', 'StrongPass!234')
        self.other = User.objects.create_user('other1', 'other1@housing.edu', 'StrongPass!234')

    def test_crud_and_ownership_enforcement(self):
        self.client.force_login(self.owner)
        create_resp = self.client.post(
            reverse('books:book_create'),
            {
                'title': 'Operating System Concepts',
                'author': 'Silberschatz',
                'isbn': '978-1119800361',
                'edition': 10,
                'copy_count': 2,
                'category': Book.CATEGORY_TEXTBOOK,
                'availability_status': Book.STATUS_AVAILABLE,
                'description': 'Clean hardcover copy.',
            },
        )
        book = Book.objects.get(title='Operating System Concepts')
        self.assertRedirects(create_resp, reverse('books:book_detail', args=[book.pk]))

        # Non-owner cannot edit, update availability, or delete (403 Forbidden)
        self.client.force_login(self.other)
        self.assertEqual(self.client.get(reverse('books:book_update', args=[book.pk])).status_code, 403)
        self.assertEqual(
            self.client.post(
                reverse('books:book_update_availability', args=[book.pk]),
                {'availability_status': Book.STATUS_BORROWED},
            ).status_code,
            403,
        )
        self.assertEqual(self.client.post(reverse('books:book_delete', args=[book.pk])).status_code, 403)

        # Owner can update and delete
        self.client.force_login(self.owner)
        self.client.post(
            reverse('books:book_update_availability', args=[book.pk]),
            {'availability_status': Book.STATUS_RESERVED},
        )
        book.refresh_from_db()
        self.assertEqual(book.availability_status, Book.STATUS_RESERVED)

        del_resp = self.client.post(reverse('books:book_delete', args=[book.pk]))
        self.assertRedirects(del_resp, reverse('books:book_list'))
        self.assertFalse(Book.objects.filter(pk=book.pk).exists())

    def test_invalid_isbn_and_bounds_rejected(self):
        self.client.force_login(self.owner)
        resp = self.client.post(
            reverse('books:book_create'),
            {
                'title': 'Bad Book',
                'author': 'Author',
                'isbn': '1234567890',  # invalid ISBN-10 check digit
                'edition': 0,
                'copy_count': 99,
                'category': Book.CATEGORY_TEXTBOOK,
                'availability_status': Book.STATUS_AVAILABLE,
            },
        )
        self.assertEqual(resp.status_code, 200)
        self.assertFalse(Book.objects.filter(title='Bad Book').exists())
        self.assertContains(resp, 'Invalid ISBN-10 check digit')

    def test_borrow_request_validation_and_creation(self):
        book = Book.objects.create(
            title='Computer Networks',
            author='Tanenbaum',
            isbn='9780132126953',
            edition=5,
            copy_count=2,
            owner=self.owner,
        )
        self.client.force_login(self.other)
        today = timezone.localdate()
        resp = self.client.post(
            reverse('books:book_detail', args=[book.pk]),
            {
                'requester_email': 'other1@housing.edu',
                'requested_copies': 1,
                'borrow_date': (today + timedelta(days=1)).isoformat(),
                'return_date': (today + timedelta(days=10)).isoformat(),
                'message': 'Would like to borrow this for the semester exam.',
            },
        )
        self.assertRedirects(resp, reverse('books:book_detail', args=[book.pk]))
        self.assertTrue(BorrowRequest.objects.filter(book=book, requester=self.other).exists())

    def test_pagination_five_per_page_and_edge_cases(self):
        for i in range(7):
            Book.objects.create(
                title=f'Textbook {i + 1}',
                author='Author Name',
                isbn='9780132126953',
                edition=1,
                copy_count=1,
                owner=self.owner,
            )

        page1 = self.client.get(reverse('books:book_list'))
        self.assertEqual(len(page1.context['page_obj']), 5)

        page2 = self.client.get(reverse('books:book_list') + '?page=2')
        self.assertEqual(len(page2.context['page_obj']), 2)

        invalid = self.client.get(reverse('books:book_list') + '?page=xyz')
        self.assertEqual(invalid.context['page_obj'].number, 1)

        out_of_range = self.client.get(reverse('books:book_list') + '?page=500')
        self.assertEqual(out_of_range.context['page_obj'].number, 2)
