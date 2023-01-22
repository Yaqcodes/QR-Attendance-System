const url = window.location.origin;

const notification = document.querySelector('.notification');
notification.style.display = 'none';


setInterval(
    () => {
        fetch(url + '/get_notifications').then((response) => response.json())
        .then((data) => {
            if (data.length > 0) {
                notification.style.display = 'block';
            }
            else {
                notification.style.display = 'none';
            }
        });
    }, 5000
)
