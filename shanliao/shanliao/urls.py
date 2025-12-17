"""
URL configuration for shanliao project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/4.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
# from django.contrib import admin
from django.conf import settings
from django.conf.urls.static import static
from django.urls import path
from chat import (register_user, login_user, add_friends, block_friends, change_personalinformation,
                  get_userinfo, get_friends_and_blocked, upload_files, email, chat_room
                  , get_private_chat_history)

urlpatterns = [
    #    path('admin/', admin.site.urls),
    path('register_user/', register_user.register_user, name='register_user'),

    path('login_user/', login_user.login_user, name='login_user'),

    path('add_friends/', add_friends.add_friends, name='add_friends'),

    path('accept_friends/', add_friends.accept_friends, name='accept_friends'),

    path('block_friends/', block_friends.block_friends, name='block_friends'),

    path('unblock_friends/', block_friends.unblock_friends, name='unblock_friends'),

    path('change_password/', change_personalinformation.change_password, name='change_password'),

    path('change_avatar/', change_personalinformation.change_avatar, name='change_avatar'),

    path('change_nickname/', change_personalinformation.change_nickname, name='change_nickname'),

    path('change_personal_message/', change_personalinformation.change_personal_message, name='change_personal_message'),

    path('get_userinfo/', get_userinfo.get_user_info, name='get_userinfo'),

    path('get_friends_and_blocked/',get_friends_and_blocked.get_friends_and_blocked,name='get_friends_and_blocked'),

    path('get_friend_requests/',add_friends.get_friend_requests,name='get_friend_requests'),

    path('reject_friends/', add_friends.reject_friends, name='reject_friends'),

    path('upload_files/', upload_files.upload_files, name='upload_files'),

    path('send_email_code/', email.send_email_code, name='send_email_code'),

    path('varify_email_code/',email.verify_email_code, name='varify_email_code'),

    path('delete_friends/', add_friends.delete_friends, name='delete_friends'),

    path('create_chatroom/', chat_room.create_chatroom, name='create_chatroom'),

    path('get_user_chatrooms/',chat_room.get_user_chatrooms,name='get_user_chatrooms'),

    path('invite_users_to_chatroom/',chat_room.invite_users_to_chatroom,name='invite_users_to_chatroom'),

    path('remove_user_from_chatroom/',chat_room.remove_user_from_chatroom,name='remove_user_from_chatroom'),

    path('disband_chatroom/',chat_room.disband_chatroom,name='disband_chatroom'),

    path('get_private_chat_history/',get_private_chat_history.get_private_chat_history,name='get_private_chat_history'),

    path('mark_message_as_read/',get_private_chat_history.mark_messages_as_read,name='mark_message_as_read'),

    path('get_chatroom_messages/',chat_room.get_chatroom_messages,name='get_chatroom_messages'),

    path('check_user_email/',email.check_user_email_match,name='check_user_email'),

    path('download_files/<str:filename>/',upload_files.download_files,name='download_files'),
]


urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
