document.addEventListener('DOMContentLoaded', function () {
    const allowedExtensions = ['jpg', 'jpeg', 'png', 'webp'];
    const maxFileSizeBytes = 2 * 1024 * 1024; // 2 MB

    function showFieldError(input, message) {
        clearFieldError(input);
        input.classList.add('is-invalid');
        const err = document.createElement('div');
        err.className = 'client-error';
        err.textContent = message;
        input.parentNode.appendChild(err);
    }

    function clearFieldError(input) {
        input.classList.remove('is-invalid');
        const existing = input.parentNode.querySelectorAll('.client-error');
        existing.forEach((el) => el.remove());
    }

    // Validate image upload inputs immediately on selection
    document.querySelectorAll('input[type="file"]').forEach(function (fileInput) {
        fileInput.addEventListener('change', function () {
            clearFieldError(fileInput);
            const file = fileInput.files[0];
            if (!file) return;

            const parts = file.name.split('.');
            const ext = parts.length > 1 ? parts.pop().toLowerCase() : '';
            if (!allowedExtensions.includes(ext)) {
                showFieldError(fileInput, 'Unsupported image format. Allowed: JPG, PNG, WEBP.');
                fileInput.value = '';
                return;
            }
            if (file.size > maxFileSizeBytes) {
                showFieldError(fileInput, 'Image file size must not exceed 2 MB.');
                fileInput.value = '';
            }
        });
    });

    // Client-side validation for workshop and proposal forms
    document.querySelectorAll('form[data-validate="true"]').forEach(function (form) {
        form.addEventListener('submit', function (event) {
            let isValid = true;

            form.querySelectorAll('input, textarea, select').forEach(function (input) {
                clearFieldError(input);

                if (input.hasAttribute('required') && !input.value.trim()) {
                    showFieldError(input, 'This field is required.');
                    isValid = false;
                    return;
                }

                if (input.type === 'email' && input.value.trim()) {
                    const emailPattern = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
                    if (!emailPattern.test(input.value.trim())) {
                        showFieldError(input, 'Please enter a valid email address.');
                        isValid = false;
                    }
                }

                if (input.type === 'number' && input.value !== '') {
                    const val = parseFloat(input.value);
                    const min = input.min !== '' ? parseFloat(input.min) : null;
                    const max = input.max !== '' ? parseFloat(input.max) : null;
                    if (isNaN(val) || (min !== null && val < min) || (max !== null && val > max)) {
                        showFieldError(input, `Value must be between ${min ?? 0} and ${max ?? 'limit'}.`);
                        isValid = false;
                    }
                }

                const minLen = input.getAttribute('minlength');
                if (minLen && input.value.trim() && input.value.trim().length < parseInt(minLen, 10)) {
                    showFieldError(input, `Must be at least ${minLen} characters.`);
                    isValid = false;
                }
            });

            // Logical time range check for workshop start_time and end_time
            const startInput = form.querySelector('input[name="start_time"]');
            const endInput = form.querySelector('input[name="end_time"]');
            if (startInput && endInput && startInput.value && endInput.value) {
                if (endInput.value <= startInput.value) {
                    showFieldError(endInput, 'End time must be after start time.');
                    isValid = false;
                }
            }

            if (!isValid) {
                event.preventDefault();
            }
        });
    });
});
