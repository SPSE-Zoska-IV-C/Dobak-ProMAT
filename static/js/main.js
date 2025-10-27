// Main JavaScript for ProjektMaster

// Auto-hide alerts after 5 seconds
document.addEventListener('DOMContentLoaded', function() {
    const alerts = document.querySelectorAll('.alert');
    alerts.forEach(alert => {
        setTimeout(() => {
            alert.style.opacity = '0';
            setTimeout(() => alert.remove(), 300);
        }, 5000);
    });
});

// Form validation
document.addEventListener('DOMContentLoaded', function() {
    const forms = document.querySelectorAll('form');
    forms.forEach(form => {
        form.addEventListener('submit', function(e) {
            const passwordField = form.querySelector('#password');
            const confirmField = form.querySelector('#password_confirm');
            
            if (passwordField && confirmField) {
                if (passwordField.value !== confirmField.value) {
                    e.preventDefault();
                    alert('Heslá sa nezhodujú!');
                    return false;
                }
            }
        });
    });
});
