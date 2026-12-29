document.addEventListener('DOMContentLoaded', () => {
    const menuBtn = document.getElementById('menu-toggle-btn');
    const sidebar = document.querySelector('.sidebar');
    
    if (menuBtn && sidebar) {
        menuBtn.addEventListener('click', (e) => {
            e.stopPropagation();
            sidebar.classList.toggle('active');
        });

        document.addEventListener('click', (e) => {
            if (window.innerWidth <= 1024 && !sidebar.contains(e.target) && sidebar.classList.contains('active')) {
                sidebar.classList.remove('active');
            }
        });
    }

    const timeDisplay = document.getElementById('live-time-display');
    if (timeDisplay) {
        const updateClock = () => {
            const now = new Date();
            const options = { 
                weekday: 'long', 
                year: 'numeric', 
                month: 'long', 
                day: 'numeric',
                hour: '2-digit',
                minute: '2-digit',
                second: '2-digit'
            };
            timeDisplay.textContent = now.toLocaleDateString('en-US', options);
        };
        updateClock();
        setInterval(updateClock, 1000);
    }

    const alerts = document.querySelectorAll('.alert');
    alerts.forEach(alert => {
        setTimeout(() => {
            alert.style.transition = 'opacity 0.5s ease, transform 0.5s ease';
            alert.style.opacity = '0';
            alert.style.transform = 'translateX(120%)';
            setTimeout(() => alert.remove(), 500);
        }, 5000);
    });

    const statusText = document.getElementById('sys-status-text');
    const statusDot = document.getElementById('sys-status-dot');
    if (statusText && statusDot) {
        fetch('/api/status')
            .then(res => res.json())
            .then(data => {
                if (data.status === 'healthy' && data.model_loaded && data.db_connected) {
                    statusText.textContent = 'ONLINE / AI LOADED';
                    statusDot.className = 'status-dot';
                } else {
                    statusText.textContent = 'SYSTEM WARNING';
                    statusDot.className = 'status-dot loading';
                }
            })
            .catch(() => {
                statusText.textContent = 'OFFLINE';
                statusDot.className = 'status-dot loading';
            });
    }
});

function showNotification(message, type = 'info') {
    const container = document.getElementById('alert-container');
    if (!container) {
        const containerDiv = document.createElement('div');
        containerDiv.id = 'alert-container';
        containerDiv.className = 'alert-container';
        document.body.appendChild(containerDiv);
    }
    
    const alert = document.createElement('div');
    alert.className = `alert alert-${type}`;
    
    let icon = '';
    if (type === 'success') icon = '<svg viewBox="0 0 24 24" width="18" height="18" fill="#10b981"><path d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm-2 15l-5-5 1.41-1.41L10 14.17l7.59-7.59L19 8l-9 9z"/></svg>';
    else if (type === 'danger') icon = '<svg viewBox="0 0 24 24" width="18" height="18" fill="#ef4444"><path d="M12 2C6.47 2 2 6.47 2 12s4.47 10 10 10 10-4.47 10-10S17.53 2 12 2zm1 15h-2v-2h2v2zm0-4h-2V7h2v6z"/></svg>';
    else icon = '<svg viewBox="0 0 24 24" width="18" height="18" fill="#00b4d8"><path d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm1 15h-2v-6h2v6zm0-8h-2V7h2v2z"/></svg>';

    alert.innerHTML = `
        ${icon}
        <span>${message}</span>
    `;
    
    document.getElementById('alert-container').appendChild(alert);
    
    setTimeout(() => {
        alert.style.transition = 'opacity 0.5s ease, transform 0.5s ease';
        alert.style.opacity = '0';
        alert.style.transform = 'translateX(120%)';
        setTimeout(() => alert.remove(), 500);
    }, 4000);
}
