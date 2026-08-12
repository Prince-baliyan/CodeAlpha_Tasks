// Main JavaScript for Project Management Tool

// Drag and drop for Kanban board
document.addEventListener('DOMContentLoaded', function() {
    const taskCards = document.querySelectorAll('.task-card');
    const taskLists = document.querySelectorAll('.task-list');

    taskCards.forEach(card => {
        card.addEventListener('dragstart', function(e) {
            e.dataTransfer.setData('text/plain', this.dataset.taskId);
        });
    });

    taskLists.forEach(list => {
        list.addEventListener('dragover', function(e) {
            e.preventDefault();
        });

        list.addEventListener('drop', function(e) {
            e.preventDefault();
            const taskId = e.dataTransfer.getData('text/plain');
            const newStatus = this.dataset.status;

            if (taskId && newStatus) {
                fetch(`/tasks/${taskId}/update-status/`, {
                    method: 'POST',
                    headers: {
                        'X-CSRFToken': getCookie('csrftoken'),
                        'Content-Type': 'application/x-www-form-urlencoded',
                    },
                    body: `status=${newStatus}`,
                }).then(response => {
                    if (response.ok) {
                        location.reload();
                    }
                });
            }
        });
    });

    // WebSocket for real-time Kanban updates
    const kanbanBoard = document.querySelector('.kanban-board');
    if (kanbanBoard) {
        const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
        const projectPk = kanbanBoard.dataset.projectPk;
        const ws = new WebSocket(`${protocol}//${window.location.host}/ws/kanban/${projectPk}/`);

        ws.onmessage = function(e) {
            const data = JSON.parse(e.data);
            if (data.type === 'task_status_updated') {
                location.reload();
            }
        };

        ws.onclose = function() {
            console.log('WebSocket disconnected');
        };
    }

    // WebSocket for real-time comments
    const taskDetail = document.querySelector('.task-detail');
    if (taskDetail) {
        const taskId = taskDetail.dataset.taskId;
        if (taskId) {
            const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
            const ws = new WebSocket(`${protocol}//${window.location.host}/ws/tasks/${taskId}/comments/`);

            ws.onmessage = function(e) {
                const data = JSON.parse(e.data);
                if (data.type === 'comment_added') {
                    location.reload();
                } else if (data.type === 'comment_deleted') {
                    location.reload();
                }
            };

            ws.onclose = function() {
                console.log('Comment WebSocket disconnected');
            };
        }
    }

    // WebSocket for real-time notifications
    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
    const notificationWs = new WebSocket(`${protocol}//${window.location.host}/ws/notifications/`);

    notificationWs.onmessage = function(e) {
        const data = JSON.parse(e.data);
        if (data.type === 'new_notification') {
            location.reload();
        }
    };

    notificationWs.onclose = function() {
        console.log('Notification WebSocket disconnected');
    };
});

function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        const cookies = document.cookie.split(';');
        for (let i = 0; i < cookies.length; i++) {
            const cookie = cookies[i].trim();
            if (cookie.substring(0, name.length + 1) === (name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}
