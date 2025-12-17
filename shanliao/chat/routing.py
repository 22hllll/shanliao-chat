from django.urls import re_path
from . import consumers

websocket_urlpatterns = [
    re_path(r'ws/chat/online/(?P<user_id>\d+)/$', consumers.PresenceConsumer.as_asgi()),
    re_path(r'ws/chat/private_chat/(?P<user_id>\d+)/$', consumers.PrivateChatConsumer.as_asgi()),
    re_path(r'ws/chat/group_chat/(?P<room_id>\w+)/$', consumers.GroupChatConsumer.as_asgi()),
]