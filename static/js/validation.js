document.addEventListener('DOMContentLoaded', function () {
    const allowedExtensions = ['jpg', 'jpeg', 'png', 'webp'];
    const maxFileSizeBytes = 2 * 1024 * 1024;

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
        input.parentNode.querySelectorAll('.client-error').forEach((el) => el.remove());
    }

    function isValidISBN(raw) {
        const cleaned = raw.replace(/[-\s]/g, '').toUpperCase();
        if (cleaned.length === 10 && /^\d{9}[\dX]$/.test(cleaned)) {
            let sum = 0;
            for (let i = 0; i < 10; i++) {
                const digit = cleaned[i] === 'X' ? 10 : parseInt(cleaned[i], 10);
                sum += digit * (10 - i);
            }
            return sum % 11 === 0;
        }
        if (cleaned.length === 13 && /^(978|979)\d{10}$/.test(cleaned)) {
            let sum = 0;
            for (let i = 0; i < 13; i++) {
                sum += parseInt(cleaned[i], 10) * (i % 2 === 0 ? 1 : 3);
            }
            return sum % 10 === 0;
        }
        return false;
    }

    document.querySelectorAll('input[type="file"]').forEach(function (fileInput) {
        fileInput.addEventListener('change', function () {
            clearFieldError(fileInput);
            const file = fileInput.files[0];
            if (!file) return;

            const ext = file.name.includes('.') ? file.name.split('.').pop().toLowerCase() : '';
            if (!allowedExtensions.includes(ext)) {
                showFieldError(fileInput, 'Unsupported avatar format. Allowed: JPG, PNG, WEBP.');
                fileInput.value = '';
                return;
            }
            if (file.size > maxFileSizeBytes) {
                showFieldError(fileInput, 'Avatar file size must not exceed 2 MB.');
                fileInput.value = '';
            }
        });
    });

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

                if (input.name === 'isbn' && input.value.trim()) {
                    if (!isValidISBN(input.value.trim())) {
                        showFieldError(input, 'Enter a valid 10-digit or 13-digit ISBN.');
                        isValid = false;
                    }
                }

                if (input.type === 'email' && input.value.trim()) {
                    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(input.value.trim())) {
                        showFieldError(input, 'Please enter a valid email address.');
                        isValid = false;
                    }
                }

                if (input.type === 'number' && input.value !== '') {
                    const val = parseFloat(input.value);
                    const min = input.min !== '' ? parseFloat(input.min) : null;
                    const max = input.max !== '' ? parseFloat(input.max) : null;
                    if (isNaN(val) || (min !== null && val < min) || (max !== null && val > max)) {
                        showFieldError(input, `Value must be between ${min ?? 1} and ${max ?? 'limit'}.`);
                        isValid = false;
                    }
                }

                const minLen = input.getAttribute('minlength');
                if (minLen && input.value.trim() && input.value.trim().length < parseInt(minLen, 10)) {
                    showFieldError(input, `Must be at least ${minLen} characters.`);
                    isValid = false;
                }
            });

            const borrowInput = form.querySelector('input[name="borrow_date"]');
            const returnInput = form.querySelector('input[name="return_date"]');
            if (borrowInput && returnInput && borrowInput.value && returnInput.value) {
                if (returnInput.value <= borrowInput.value) {
                    showFieldError(returnInput, 'Return date must be after borrow date.');
                    isValid = false;
                }
            }

            if (!isValid) {
                event.preventDefault();
            }
        });
    });
});
