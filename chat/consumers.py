import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from django.contrib.auth.models import User
from .models import Message


class ChatConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.user = self.scope['user']
        if self.user.is_anonymous:
            await self.close()
            return
        
        self.room_group_name = f'user_{self.user.id}'
        
        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )
        
        await self.accept()

    async def disconnect(self, close_code):
        if hasattr(self, 'room_group_name'):
            await self.channel_layer.group_discard(
                self.room_group_name,
                self.channel_name
            )

    async def receive(self, text_data):
        data = json.loads(text_data)
        message_type = data.get('type')
        
        if message_type == 'chat_message':
            recipient_username = data['recipient']
            encrypted_content = data['encrypted_content']
            msg_type = data.get('message_type', 1)
            
            message = await self.save_message(
                recipient_username,
                encrypted_content,
                msg_type
            )
            
            if message:
                recipient_id = await self.get_user_id(recipient_username)
                
                await self.channel_layer.group_send(
                    f'user_{recipient_id}',
                    {
                        'type': 'chat_message',
                        'message': {
                            'id': message.id,
                            'sender': self.user.username,
                            'encrypted_content': encrypted_content,
                            'message_type': msg_type,
                            'timestamp': message.timestamp.isoformat()
                        }
                    }
                )
                
                await self.send(text_data=json.dumps({
                    'type': 'message_sent',
                    'message': {
                        'id': message.id,
                        'recipient': recipient_username,
                        'encrypted_content': encrypted_content,
                        'message_type': msg_type,
                        'timestamp': message.timestamp.isoformat()
                    }
                }))

    async def chat_message(self, event):
        await self.send(text_data=json.dumps({
            'type': 'new_message',
            'message': event['message']
        }))

    @database_sync_to_async
    def save_message(self, recipient_username, encrypted_content, message_type):
        try:
            recipient = User.objects.get(username=recipient_username)
            message = Message.objects.create(
                sender=self.user,
                recipient=recipient,
                encrypted_content=encrypted_content,
                message_type=message_type
            )
            return message
        except User.DoesNotExist:
            return None

    @database_sync_to_async
    def get_user_id(self, username):
        try:
            user = User.objects.get(username=username)
            return user.id
        except User.DoesNotExist:
            return None
