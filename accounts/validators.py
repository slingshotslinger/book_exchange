import os
from django.core.exceptions import ValidationError
from PIL import Image, UnidentifiedImageError

ALLOWED_IMAGE_EXTENSIONS = {'.jpg', '.jpeg', '.png', '.webp'}
ALLOWED_IMAGE_FORMATS = {'JPEG', 'PNG', 'WEBP'}
MAX_IMAGE_SIZE_BYTES = 2 * 1024 * 1024  # 2 MB


def validate_avatar_image(file):
    """Validate uploaded avatar extension, file size, and actual image content."""
    if not file:
        return

    ext = os.path.splitext(file.name)[1].lower()
    if ext not in ALLOWED_IMAGE_EXTENSIONS:
        raise ValidationError(
            'Unsupported avatar format. Please upload a JPG, PNG, or WEBP image.'
        )

    if file.size > MAX_IMAGE_SIZE_BYTES:
        raise ValidationError(
            f'Avatar file size must not exceed 2 MB (uploaded: {file.size / (1024 * 1024):.2f} MB).'
        )

    try:
        pos = file.tell() if hasattr(file, 'tell') else None
        img = Image.open(file)
        img.verify()
        if img.format not in ALLOWED_IMAGE_FORMATS:
            raise ValidationError(
                'Invalid image content. Only JPG, PNG, and WEBP files are allowed.'
            )
        if pos is not None and hasattr(file, 'seek'):
            file.seek(pos)
    except (UnidentifiedImageError, OSError, ValueError):
        raise ValidationError('The uploaded file is not a valid or readable image.')
