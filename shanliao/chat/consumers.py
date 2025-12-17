
import asyncio
from django.utils import timezone
from .models import  PrivateMessage, Friendship
import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from .models import ChatRoom, User, Message



user_channel_map = {}

class PresenceConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.user_id = self.scope['url_route']['kwargs']['user_id']
        user_channel_map[str(self.user_id)] = self.channel_name
        await self.accept()
        await self.set_user_online(self.user_id)
        print(f"User {self.user_id} connected.")

        # 启动心跳检查
        self.is_alive = True
        self.heartbeat_task = asyncio.create_task(self.heartbeat_check())

    async def disconnect(self, close_code):
        user_channel_map.pop(str(self.user_id), None)
        await self.set_user_offline(self.user_id)
        print(f"User {self.user_id} disconnected.")

        # 停止心跳检查任务
        if hasattr(self, 'heartbeat_task'):
            self.heartbeat_task.cancel()

    async def receive(self, text_data):
        data = json.loads(text_data)

        # 心跳回应处理
        if data.get('type') == 'pong':
            self.is_alive = True

        # 你可以在这里继续处理其他消息类型...
        if data.get('type') == 'online_list':
            user_id = data.get('user_id')
            online_friends = await self.get_online_status(user_id)
            await self.send(text_data=json.dumps({
                'type': 'online_status_response',
                'online_friends': online_friends
            }))


    async def heartbeat_check(self):
        """
        定时发送 ping，如果一段时间内未收到 pong，则断开连接
        """
        try:
            while True:
                await asyncio.sleep(30)  # 每 30 秒检查一次
                if not self.is_alive:
                    print(f"User {self.user_id} no heartbeat, closing.")
                    await self.close()
                    break
                self.is_alive = False
                await self.send(text_data=json.dumps({'type': 'ping'}))
        except asyncio.CancelledError:
            pass  # 正常断开或重连时取消任务不会报错

    @database_sync_to_async
    def set_user_online(self, user_id):
        try:
            user = User.objects.get(id=user_id)
            user.is_online = True
            user.save()
        except User.DoesNotExist:
            pass

    @database_sync_to_async
    def set_user_offline(self, user_id):
        try:
            user = User.objects.get(id=user_id)
            user.is_online = False
            user.last_online = timezone.now()
            user.save()
        except User.DoesNotExist:
            pass

    # 好友申请通知推送（不变）
    async def notify_friend_request(self, event):
        await self.send(text_data=json.dumps({
            'type': 'friend_request',
            'from_user_id': event.get('from_user_id'),
            'nickname': event.get('nickname'),
            'message': '你收到一个新的好友申请'
        }))

    @database_sync_to_async
    def get_online_status(self, user_id):
        # 获取当前用户的好友列表
        online_friends = []

        # 首先添加当前用户自己的信息
        try:
            current_user = User.objects.get(id=user_id)
            online_friends.append({
                'user_id': current_user.id,
                'nickname': current_user.nickname,
                'avatar': current_user.avatar.url if current_user.avatar else None,
                'online': current_user.is_online,
                'is_self': True  # 添加标记表示这是用户自己
            })
        except User.DoesNotExist:
            pass

        # 查询当前用户是发起方(from_user)且状态为已接受的好友关系
        accepted_friendships = Friendship.objects.filter(
            from_user_id=user_id,
            status='accepted'
        ).select_related('to_user')

        for friendship in accepted_friendships:
            friend_user = friendship.to_user
            online_friends.append({
                'user_id': friend_user.id,
                'nickname': friend_user.nickname,
                'avatar': friend_user.avatar.url if friend_user.avatar else None,
                'online': friend_user.is_online,
                'is_self': False  # 标记这是好友
            })

        return online_friends

class PrivateChatConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.user_id = int(self.scope['url_route']['kwargs']['user_id'])
        user_channel_map[str(self.user_id)] = self.channel_name
        await self.accept()
        print(f"[私聊连接] 用户 {self.user_id} connected")

    async def disconnect(self, close_code):
        user_channel_map.pop(str(self.user_id), None)
        print(f"[私聊断开] 用户 {self.user_id} disconnected")

    async def receive(self, text_data):
        try:
            data = json.loads(text_data)
            msg_type = data.get('type')

            if msg_type == 'private_message':
                await self.handle_private_message(data)
            elif msg_type in ['offer', 'answer', 'ice']:
                await self.handle_webrtc_signal(data)
            elif msg_type in ['call_request', 'call_response', 'call_end','call_rejected']:
                await self.forward_signal(data)
            else:
                await self.safe_send({
                    'type': 'error',
                    'msg': '未知消息类型'
                })
        except Exception as e:
            print(f"[消息处理异常] 用户 {self.user_id}：{e}")
            await self.safe_send({
                'type': 'error',
                'msg': '服务器处理消息异常'
            })

    async def handle_private_message(self, data):
        to_user_id = data.get('to_user_id')
        msg_type = data.get('message_type', 'text')
        content = data.get('content', '')
        timestamp = timezone.now()

        # 判断是否是好友关系
        is_friend = await self.check_friendship(self.user_id, to_user_id)
        if not is_friend:
            await self.safe_send({
                'type': 'error',
                'msg': '你们尚未成为好友，不能发送消息'
            })
            return

        # 存入数据库
        await self.save_message(self.user_id, to_user_id, msg_type, content, timestamp)

        # 转发给对方
        to_channel = user_channel_map.get(str(to_user_id))
        if to_channel:
            await self.channel_layer.send(to_channel, {
                'type': 'private_message',
                'from_user_id': self.user_id,
                'message_type': msg_type,
                'content': content,
                'timestamp': str(timestamp)
            })

    async def private_message(self, event):
        await self.safe_send({
            'type': 'private_message',
            'from_user_id': event['from_user_id'],
            'message_type': event['message_type'],
            'content': event['content'],
            'timestamp': event['timestamp']
        })

    async def handle_webrtc_signal(self, data):
        to_user_id = data.get('to_user_id')
        signal_type = data.get('type')
        signal_data = data.get('data')

        to_channel = user_channel_map.get(str(to_user_id))
        if to_channel:
            await self.channel_layer.send(to_channel, {
                'type': 'webrtc_signal',
                'from_user_id': self.user_id,
                'signal_type': signal_type,
                'data': signal_data
            })

    async def webrtc_signal(self, event):
        await self.safe_send({
            'type': event['signal_type'],
            'from_user_id': event['from_user_id'],
            'data': event['data']
        })


    async def forward_signal(self, data):
        to_user_id = data.get('to_user_id')
        signal_type = data.get('type')

        to_channel = user_channel_map.get(str(to_user_id))
        if to_channel:
            payload = data.copy()
            payload.pop('type', None)
            payload.pop('to_user_id', None)

            await self.channel_layer.send(to_channel, {
                'type': 'forward_signal',
                'from_user_id': self.user_id,
                'signal_type': signal_type,
                'data': payload  # data 是 dict
            })
            print(f"[转发信令] type: {data.get('type')} from {self.user_id} -> {to_user_id}")

    async def forward_signal(self, event):
        """处理转发的信令消息"""
        await self.safe_send({
            'type': event['signal_type'],
            'from_user_id': event['from_user_id'],
            **event['data']
        })

    async def safe_send(self, data):
        try:
            await self.send(text_data=json.dumps(data))
        except Exception as e:
            print(f"[发送失败] 用户 {self.user_id}：{e}")

    @database_sync_to_async
    def check_friendship(self, user1_id, user2_id):
        return Friendship.are_friends(user1_id, user2_id)

    @database_sync_to_async
    def save_message(self, from_user_id, to_user_id, msg_type, content, timestamp):
        PrivateMessage.objects.create(
            sender_id=from_user_id,
            receiver_id=to_user_id,
            message_type=msg_type,
            content=content,
            timestamp=timestamp
        )

class GroupChatConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        # 从url路由获取群聊id（假设url为/ws/chat/groupchat/<room_id>/）
        self.room_id = self.scope['url_route']['kwargs']['room_id']
        self.room_group_name = f'groupchat_{self.room_id}'  # 频道组名

        # 将连接加入组
        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )

        await self.accept()
        print(f"用户连接到群聊: {self.room_id}")

    async def disconnect(self, close_code):
        # 离开组
        await self.channel_layer.group_discard(
            self.room_group_name,
            self.channel_name
        )
        print(f"用户离开群聊: {self.room_id}")

    async def receive(self, text_data):
        data = json.loads(text_data)

        message_type = data.get("message_type", "text")
        content = data.get("content", "")
        sender_id = data.get("sender_id")

        # 保存消息到数据库
        message = await self.save_message(self.room_id, sender_id, message_type, content)

        # 发送消息到组
        await self.channel_layer.group_send(
            self.room_group_name,
            {
                "type": "groupchat_message",
                "message_type": message.message_type,
                "content": message.content,
                "sender_id": message.sender.id,
                "sender_username": message.sender.username,
                "timestamp": message.timestamp.strftime('%Y-%m-%d %H:%M:%S')
            }
        )

    async def groupchat_message(self, event):
        # 向 WebSocket 发送消息
        await self.send(text_data=json.dumps({
            "message_type": event["message_type"],
            "content": event["content"],
            "sender_id": event["sender_id"],
            "sender_username": event["sender_username"],
            "timestamp": event["timestamp"]
        }))

    @database_sync_to_async
    def save_message(self, room_id, sender_id, message_type, content):
        room = ChatRoom.objects.get(id=room_id)
        sender = User.objects.get(id=sender_id)
        return Message.objects.create(
            chatroom=room,
            sender=sender,
            message_type=message_type,
            content=content
        )

