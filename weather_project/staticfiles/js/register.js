document.addEventListener('DOMContentLoaded', function() {
    // Toggle password visibility for password1
    const togglePasswordBtn1 = document.getElementById('togglePassword1');
    const passwordInput1 = document.querySelector('input[name="password1"]');
    
    if (togglePasswordBtn1 && passwordInput1) {
        togglePasswordBtn1.addEventListener('click', function() {
            const type = passwordInput1.getAttribute('type') === 'password' ? 'text' : 'password';
            passwordInput1.setAttribute('type', type);
            
            const icon = togglePasswordBtn1.querySelector('i');
            if (type === 'text') {
                icon.classList.remove('bi-eye-slash');
                icon.classList.add('bi-eye');
            } else {
                icon.classList.remove('bi-eye');
                icon.classList.add('bi-eye-slash');
            }
        });
    }

    // Toggle password visibility for password2
    const togglePasswordBtn2 = document.getElementById('togglePassword2');
    const passwordInput2 = document.querySelector('input[name="password2"]');
    
    if (togglePasswordBtn2 && passwordInput2) {
        togglePasswordBtn2.addEventListener('click', function() {
            const type = passwordInput2.getAttribute('type') === 'password' ? 'text' : 'password';
            passwordInput2.setAttribute('type', type);
            
            const icon = togglePasswordBtn2.querySelector('i');
            if (type === 'text') {
                icon.classList.remove('bi-eye-slash');
                icon.classList.add('bi-eye');
            } else {
                icon.classList.remove('bi-eye');
                icon.classList.add('bi-eye-slash');
            }
        });
    }

    // Password strength indicator
    const strengthBar = document.getElementById('strengthBar');
    const strengthText = document.getElementById('strengthText');

    if (passwordInput1 && strengthBar && strengthText) {
        passwordInput1.addEventListener('input', function() {
            const strength = calculatePasswordStrength(this.value);
            updateStrengthIndicator(strength);
        });
    }

    function calculatePasswordStrength(password) {
        let score = 0;
        
        if (!password) return { level: 0, text: '', color: '' };
        
        if (password.length >= 8) score += 1;
        if (password.length >= 12) score += 1;
        if (/\d/.test(password)) score += 1;
        if (/[a-z]/.test(password)) score += 1;
        if (/[A-Z]/.test(password)) score += 1;
        if (/[^a-zA-Z0-9]/.test(password)) score += 1;
        
        if (score <= 2) {
            return { level: 25, text: 'Weak password', color: 'bg-danger' };
        } else if (score <= 3) {
            return { level: 50, text: 'Fair password', color: 'bg-warning' };
        } else if (score <= 4) {
            return { level: 75, text: 'Good password', color: 'bg-info' };
        } else {
            return { level: 100, text: 'Strong password', color: 'bg-success' };
        }
    }

    function updateStrengthIndicator(strength) {
        strengthBar.style.width = strength.level + '%';
        strengthBar.setAttribute('aria-valuenow', strength.level);
        strengthBar.className = 'progress-bar ' + strength.color;
        strengthText.textContent = strength.text;
    }

    // Form submit with loading state
    const registerForm = document.getElementById('registerForm');
    const registerBtn = document.getElementById('registerBtn');

    if (registerForm && registerBtn) {
        registerForm.addEventListener('submit', function() {
            const btnText = registerBtn.querySelector('.btn-text');
            const btnLoader = registerBtn.querySelector('.btn-loader');
            
            if (btnText && btnLoader) {
                btnText.classList.add('d-none');
                btnLoader.classList.remove('d-none');
            }
            registerBtn.disabled = true;
        });
    }
});
