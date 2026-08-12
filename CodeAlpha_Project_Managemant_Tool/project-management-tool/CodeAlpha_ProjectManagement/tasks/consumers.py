from channels.generic.websocket import AsyncJsonWebsocketConsumer
from channels.db import database_sync_to_async
from .models import Task

class TaskStatusConsumer(AsyncJsonWebsocketConsumer):
    async def connect(self):
        self.project_pk = self.scope['url_route']['kwargs']['project_pk']
        self.group_name = f'kanban_{self.project_pk}'

        await self.channel_layer.group_add(
            self.group_name,
            self.channel_name
        )
        await self.accept()

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(
            self.group_name,
            self.channel_name
        )

    async def receive_json(self, content):
        task_id = content.get('task_id')
        new_status = content.get('status')
        
        if task_id and new_status:
            await self.update_task_status(task_id, new_status)
            await self.channel_layer.group_send(
                self.group_name,
                {
                    'type': 'task_status_updated',
                    'task_id': task_id,
                    'status': new_status,
                }
            )

    async def task_status_updated(self, event):
        await self.send_json(event)

    @database_sync_to_async
    def update_task_status(self, task_id, new_status):
        try:
            task = Task.objects.get(pk=task_id)
            if task.project.pk == int(self.project_pk):
                task.status = new_status
                task.save()
        except Task.DoesNotExist:
            pass
