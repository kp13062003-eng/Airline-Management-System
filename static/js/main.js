// Mobile Navigation Toggle
const navToggle = document.getElementById('navToggle');
const navMenu = document.getElementById('navMenu');

if (navToggle) {
    navToggle.addEventListener('click', () => {
        navMenu.classList.toggle('active');
    });
}

// Close mobile menu when clicking outside
document.addEventListener('click', (e) => {
    if (!navToggle.contains(e.target) && !navMenu.contains(e.target)) {
        navMenu.classList.remove('active');
    }
});

// Flash Messages Auto-hide
const alerts = document.querySelectorAll('.alert');
alerts.forEach(alert => {
    setTimeout(() => {
        alert.style.opacity = '0';
        setTimeout(() => {
            alert.remove();
        }, 300);
    }, 5000);
});

// Close alert button
document.querySelectorAll('.close-alert').forEach(button => {
    button.addEventListener('click', (e) => {
        const alert = e.target.closest('.alert');
        alert.style.opacity = '0';
        setTimeout(() => {
            alert.remove();
        }, 300);
    });
});

// Seat Selection
const seats = document.querySelectorAll('.seat:not(:disabled)');
seats.forEach(seat => {
    seat.addEventListener('click', function() {
        // Remove selected class from all seats
        seats.forEach(s => s.classList.remove('selected'));
        // Add selected class to clicked seat
        this.classList.add('selected');
    });
});

// Form Validation
const forms = document.querySelectorAll('form');
forms.forEach(form => {
    form.addEventListener('submit', (e) => {
        const requiredFields = form.querySelectorAll('[required]');
        let isValid = true;
        
        requiredFields.forEach(field => {
            if (!field.value.trim()) {
                field.style.borderColor = 'var(--danger-color)';
                isValid = false;
            } else {
                field.style.borderColor = '';
            }
        });
        
        if (!isValid) {
            e.preventDefault();
            showAlert('Please fill in all required fields', 'danger');
        }
    });
});

// Show Alert Function
function showAlert(message, type) {
    const alertContainer = document.querySelector('.flash-messages');
    const alert = document.createElement('div');
    alert.className = `alert alert-${type}`;
    alert.innerHTML = `
        ${message}
        <button class="close-alert"><i class="fas fa-times"></i></button>
    `;
    
    alertContainer.appendChild(alert);
    
    setTimeout(() => {
        alert.style.opacity = '0';
        setTimeout(() => {
            alert.remove();
        }, 300);
    }, 5000);
    
    // Add close button functionality
    alert.querySelector('.close-alert').addEventListener('click', () => {
        alert.style.opacity = '0';
        setTimeout(() => {
            alert.remove();
        }, 300);
    });
}

// Loading Spinner
function showSpinner() {
    const spinner = document.createElement('div');
    spinner.className = 'spinner';
    spinner.id = 'spinner';
    document.body.appendChild(spinner);
}

function hideSpinner() {
    const spinner = document.getElementById('spinner');
    if (spinner) {
        spinner.remove();
    }
}

// Add loading state to forms
forms.forEach(form => {
    form.addEventListener('submit', () => {
        const submitBtn = form.querySelector('[type="submit"]');
        if (submitBtn) {
            submitBtn.disabled = true;
            submitBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Loading...';
        }
    });
});