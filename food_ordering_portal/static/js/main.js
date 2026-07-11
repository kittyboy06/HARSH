document.addEventListener('DOMContentLoaded', function() {
    // ----------------------------------------------------
    // 1. Dark Mode / Theme Toggle Management
    // ----------------------------------------------------
    const themeToggleBtn = document.getElementById('theme-toggle-btn');
    const themeIcon = themeToggleBtn ? themeToggleBtn.querySelector('i') : null;
    
    // Check local storage or defaults
    const currentTheme = localStorage.getItem('theme') || 'light';
    
    if (currentTheme === 'dark') {
        document.body.classList.add('dark-theme');
        if (themeIcon) {
            themeIcon.classList.remove('fa-moon');
            themeIcon.classList.add('fa-sun');
        }
    }
    
    if (themeToggleBtn) {
        themeToggleBtn.addEventListener('click', function() {
            document.body.classList.toggle('dark-theme');
            let theme = 'light';
            
            if (document.body.classList.contains('dark-theme')) {
                theme = 'dark';
                if (themeIcon) {
                    themeIcon.classList.remove('fa-moon');
                    themeIcon.classList.add('fa-sun');
                }
            } else {
                if (themeIcon) {
                    themeIcon.classList.remove('fa-sun');
                    themeIcon.classList.add('fa-moon');
                }
            }
            localStorage.setItem('theme', theme);
        });
    }

    // ----------------------------------------------------
    // 2. Mobile Sidebar Toggle
    // ----------------------------------------------------
    const sidebarCollapse = document.getElementById('sidebarCollapse');
    const sidebar = document.getElementById('sidebar');
    
    if (sidebarCollapse && sidebar) {
        sidebarCollapse.addEventListener('click', function() {
            sidebar.classList.toggle('active');
        });
    }

    // ----------------------------------------------------
    // 3. Real-time Place Order Cart Calculation
    // ----------------------------------------------------
    const qtyInputs = document.querySelectorAll('.qty-input');
    const orderTotalDisplay = document.getElementById('order-total');
    const submitOrderBtn = document.getElementById('submit-order-btn');
    
    function calculateTotal() {
        let total = 0.0;
        let selectedCount = 0;
        
        qtyInputs.forEach(input => {
            const quantity = parseInt(input.value) || 0;
            const price = parseFloat(input.getAttribute('data-price')) || 0.0;
            const itemId = input.getAttribute('data-id');
            const rowSubtotalElement = document.getElementById(`subtotal-${itemId}`);
            
            // Calculate item subtotal
            const subtotal = quantity * price;
            
            // Update row subtotal display if exists
            if (rowSubtotalElement) {
                rowSubtotalElement.textContent = `$${subtotal.toFixed(2)}`;
            }
            
            if (quantity > 0) {
                total += subtotal;
                selectedCount += quantity;
            }
        });
        
        // Update grand total
        if (orderTotalDisplay) {
            orderTotalDisplay.textContent = `$${total.toFixed(2)}`;
        }
        
        // Enable/Disable checkout button based on quantity selection
        if (submitOrderBtn) {
            if (selectedCount > 0) {
                submitOrderBtn.removeAttribute('disabled');
            } else {
                submitOrderBtn.setAttribute('disabled', 'true');
            }
        }
    }
    
    // Bind change/input events for real-time math updates
    if (qtyInputs.length > 0) {
        qtyInputs.forEach(input => {
            input.addEventListener('input', calculateTotal);
            input.addEventListener('change', calculateTotal);
            
            // Limit minimum to 0
            input.addEventListener('keypress', function(e) {
                if (e.key === '-' || e.key === 'e') {
                    e.preventDefault();
                }
            });
        });
        // Run initial calculations
        calculateTotal();
    }
});

// ----------------------------------------------------
// 4. Invoice Print Helper
// ----------------------------------------------------
function printInvoice() {
    window.print();
}
