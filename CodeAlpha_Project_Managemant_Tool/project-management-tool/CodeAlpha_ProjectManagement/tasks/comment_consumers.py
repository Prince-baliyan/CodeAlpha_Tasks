from channels.generic.websocket import AsyncJsonWebsocketConsumer
from channels.db import database_sync_to_async
from comments.models import Comment
from tasks.models import Task
from projects.models import Project

class CommentConsumer(AsyncJsonWebsocketConsumer):
    async def connect(self):
        self.task_pk = self.scope['url_route']['kwargs']['task_pk']
        self.group_name = f'task_{self.task_pk}_comments'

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
        action = content.get('action')
        if action == 'add_comment':
            await self.add_comment(content)
        elif action == 'delete_comment':
            await self.delete_comment(content)

    async def add_comment(self, content):
        task_id = content.get('task_id')
        user_id = content.get('user_id')
        comment_text = content.get('content', '').strip()
        
        if task_id and user_id and comment_text:
            comment = await self.create_comment(task_id, user_id, comment_text)
            await self.channel_layer.group_send(
                self.group_name,
                {
                    'type': 'comment_added',
                    'comment': comment,
                }
            )

    async def delete_comment(self, content):
        comment_id = content.get('comment_id')
        user_id = content.get('user_id')
        
        if comment_id and user_id:
            success = await self.remove_comment(comment_id, user_id)
            if success:
                await self.channel_layer.group_send(
                    self.group_name,
                    {
                        'type': 'comment_deleted',
                        'comment_id': comment_id,
                    }
                )

    async def comment_added(self, event):
        await self.send_json(event)

    async def comment_deleted(self, event):
        await self.send_json(event)

    @database_sync_to_async
    def create_comment(self, task_id, user_id, content):
        return {
            'id': None,
            'user': user_id,
            'content': content,
            'created_at': '',
        }

    @database_sync_to_async
    def remove_comment(self, comment_id, user_id):
        try:
            comment = Comment.objects.get(pk=comment_id)
            if comment.user.pk == int(user_id):
                comment.delete()
                return True
            task = comment.task
            if ProjectMember.objects.filter(project=task.project, user_id=user_id, role='owner').exists():
                comment.delete()
                return True
        except Comment.DoesNotExist:
            pass
        return False
