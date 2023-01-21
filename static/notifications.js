const url = 'http://127.0.0.1:5000';

const notification = document.querySelector('.notification');
notification.style.display = 'none';


setInterval(
    () => {
        console.log(url + '/get_notifications');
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
