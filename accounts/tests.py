import io
from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.urls import reverse
from PIL import Image

from .models import UserProfile


def make_test_image(fmt='PNG', name='avatar.png', size=(40, 40)):
    buf = io.BytesIO()
    img = Image.new('RGB', size, color=(30, 58, 95))
    img.save(buf, format=fmt)
    buf.seek(0)
    return SimpleUploadedFile(name, buf.read(), content_type=f'image/{fmt.lower()}')


class AuthAndAvatarTests(TestCase):
    def test_signup_with_valid_avatar_login_logout(self):
        avatar = make_test_image('PNG', 'resident.png')
        resp = self.client.post(
            reverse('accounts:signup'),
            {
                'username': 'resident1',
                'first_name': 'Riya',
                'last_name': 'Sen',
                'email': 'riya@housing.edu',
                'room_number': 'Block A - 101',
                'password1': 'StrongPass!234',
                'password2': 'StrongPass!234',
                'avatar': avatar,
            },
        )
        self.assertRedirects(resp, reverse('books:book_list'))
        user = User.objects.get(username='resident1')
        self.assertTrue(UserProfile.objects.filter(user=user).exists())
        self.assertTrue(bool(user.profile.avatar))

        logout_resp = self.client.post(reverse('accounts:logout'))
        self.assertRedirects(logout_resp, reverse('books:book_list'))

        login_resp = self.client.post(
            reverse('accounts:login'),
            {'username': 'resident1', 'password': 'StrongPass!234'},
        )
        self.assertRedirects(login_resp, reverse('books:book_list'))

    def test_invalid_avatar_extension_and_size_rejected(self):
        bad_ext = SimpleUploadedFile('doc.pdf', b'%PDF-1.4', content_type='application/pdf')
        resp = self.client.post(
            reverse('accounts:signup'),
            {
                'username': 'resident2',
                'first_name': 'Sam',
                'last_name': 'Roy',
                'email': 'sam@housing.edu',
                'password1': 'StrongPass!234',
                'password2': 'StrongPass!234',
                'avatar': bad_ext,
            },
        )
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, 'Unsupported avatar format')

        oversized = SimpleUploadedFile('big.png', b'0' * (2 * 1024 * 1024 + 50), content_type='image/png')
        resp2 = self.client.post(
            reverse('accounts:signup'),
            {
                'username': 'resident3',
                'first_name': 'Tom',
                'last_name': 'Das',
                'email': 'tom@housing.edu',
                'password1': 'StrongPass!234',
                'password2': 'StrongPass!234',
                'avatar': oversized,
            },
        )
        self.assertEqual(resp2.status_code, 200)
        self.assertContains(resp2, 'must not exceed 2 MB')

    def test_avatar_replacement(self):
        user = User.objects.create_user('resident4', 'r4@housing.edu', 'StrongPass!234')
        UserProfile.objects.create(user=user, room_number='Block C - 302')
        self.client.force_login(user)

        new_avatar = make_test_image('WEBP', 'updated.webp')
        resp = self.client.post(
            reverse('accounts:profile'),
            {
                'first_name': 'R4',
                'last_name': 'User',
                'email': 'r4@housing.edu',
                'room_number': 'Block C - 305',
                'bio': 'Looking for OS textbooks',
                'avatar': new_avatar,
            },
        )
        self.assertRedirects(resp, reverse('accounts:profile'))
        user.refresh_from_db()
        self.assertEqual(user.profile.room_number, 'Block C - 305')
        self.assertTrue(user.profile.avatar.name.endswith('.webp'))
