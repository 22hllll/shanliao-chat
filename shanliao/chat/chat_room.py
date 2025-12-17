import json
from django.http import JsonResponse
from .models import ChatRoom, User
from django.views.decorators.csrf import csrf_exempt

@csrf_exempt
def create_chatroom(request):
    if request.method != "POST":
        return JsonResponse({"error": "仅支持 POST 请求"}, status=405)

    try:
        data = json.loads(request.body)

        room_name = data.get("name")
        participant_ids = data.get("participant_ids", [])
        creator_id = data.get("creator_id")

        if not room_name:
            return JsonResponse({"error": "缺少群聊名称"}, status=400)
        if not creator_id:
            return JsonResponse({"error": "缺少群主 ID"}, status=400)

        # 校验群主用户是否存在
        try:
            creator = User.objects.get(id=creator_id)
        except User.DoesNotExist:
            return JsonResponse({"error": "指定群主不存在"}, status=404)

        # 检查重名群聊
        if ChatRoom.objects.filter(name=room_name).exists():
            return JsonResponse({"error": "群聊名称已存在"}, status=400)

        # 创建群聊并指定群主
        room = ChatRoom.objects.create(name=room_name, creator=creator)

        # 群主自动加入群聊
        all_participant_ids = list(set(participant_ids + [creator_id]))
        participants = User.objects.filter(id__in=all_participant_ids)
        room.participants.set(participants)

        return JsonResponse({
            "message": "群聊创建成功",
            "room_id": room.id,
            "room_name": room.name,
            "creator": {
                "id": creator.id,
                "username": creator.username
            },
            "participants": list(participants.values("id", "username"))
        })

    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)


@csrf_exempt
def get_user_chatrooms(request):
    if request.method != "POST":
        return JsonResponse({"error": "仅支持 POST 请求"}, status=405)
    try:
        data = json.loads(request.body)
        user_id = data.get("user_id")
        if not user_id:
            return JsonResponse({"error": "缺少 user_id"}, status=400)

        user = User.objects.get(id=user_id)

        chatrooms = ChatRoom.objects.filter(participants=user).distinct()

        data = []
        for room in chatrooms:
            data.append({
                "room_id": room.id,
                "room_name": room.name,
                "creator": {
                    "id": room.creator.id if room.creator else None,
                    "username": room.creator.username if room.creator else None
                },
                "created_at": room.created_at.strftime("%Y-%m-%d %H:%M:%S"),
                "member_count": room.participants.count()
            })

        return JsonResponse({"chatrooms": data})
    except User.DoesNotExist:
        return JsonResponse({"error": "用户不存在"}, status=404)
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)

@csrf_exempt
def invite_users_to_chatroom(request):
    if request.method != "POST":
        return JsonResponse({"error": "仅支持 POST 请求"}, status=405)

    try:
        data = json.loads(request.body)
        room_id = data.get("room_id")
        user_ids = data.get("user_ids", [])

        if not room_id or not user_ids:
            return JsonResponse({"error": "缺少 room_id 或 user_ids"}, status=400)

        try:
            room = ChatRoom.objects.get(id=room_id)
        except ChatRoom.DoesNotExist:
            return JsonResponse({"error": "群聊不存在"}, status=404)

        users = User.objects.filter(id__in=user_ids)
        if not users.exists():
            return JsonResponse({"error": "用户不存在"}, status=404)

        # 添加用户到群聊（去重）
        for user in users:
            room.participants.add(user)

        room.save()

        return JsonResponse({
            "message": "用户已成功加入群聊",
            "room_id": room.id,
            "room_name": room.name,
            "participants": list(room.participants.values("id", "username"))
        })

    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)

@csrf_exempt
def remove_user_from_chatroom(request):
    if request.method != "POST":
        return JsonResponse({"error": "仅支持 POST 请求"}, status=405)

    try:
        data = json.loads(request.body)
        room_id = data.get("room_id")
        operator_id = data.get("operator_id")  # 操作者ID
        target_user_id = data.get("target_user_id")  # 要被踢出的用户ID

        if not all([room_id, operator_id, target_user_id]):
            return JsonResponse({"error": "缺少必要参数(room_id, operator_id, target_user_id)"}, status=400)

        try:
            room = ChatRoom.objects.get(id=room_id)
            operator = User.objects.get(id=operator_id)
            target_user = User.objects.get(id=target_user_id)
        except (ChatRoom.DoesNotExist, User.DoesNotExist) as e:
            return JsonResponse({"error": "群聊或用户不存在"}, status=404)

        # 验证操作者是否是群主
        if room.creator != operator:
            return JsonResponse({"error": "只有群主可以踢人"}, status=403)

        # 不能踢出群主自己
        if target_user == operator:
            return JsonResponse({"error": "群主不能踢出自己"}, status=400)

        # 检查目标用户是否在群聊中
        if not room.participants.filter(id=target_user_id).exists():
            return JsonResponse({"error": "目标用户不在群聊中"}, status=400)

        # 执行踢人操作
        room.participants.remove(target_user)

        return JsonResponse({
            "message": "用户已成功踢出群聊",
            "room_id": room.id,
            "room_name": room.name,
            "removed_user": {
                "id": target_user.id,
                "username": target_user.username
            },
            "remaining_participants": list(room.participants.values("id", "username"))
        })

    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)

@csrf_exempt
def disband_chatroom(request):
    if request.method != "POST":
        return JsonResponse({"error": "仅支持 POST 请求"}, status=405)

    try:
        data = json.loads(request.body)
        room_id = data.get("room_id")
        operator_id = data.get("operator_id")  # 操作者ID

        if not all([room_id, operator_id]):
            return JsonResponse({"error": "缺少必要参数(room_id, operator_id)"}, status=400)

        try:
            room = ChatRoom.objects.get(id=room_id)
            operator = User.objects.get(id=operator_id)
        except (ChatRoom.DoesNotExist, User.DoesNotExist) as e:
            return JsonResponse({"error": "群聊或用户不存在"}, status=404)

        # 验证操作者是否是群主
        if room.creator != operator:
            return JsonResponse({"error": "只有群主可以解散群聊"}, status=403)

        # 记录解散的群聊信息用于返回
        room_info = {
            "id": room.id,
            "name": room.name,
            "creator": {
                "id": operator.id,
                "username": operator.username
            },
            "member_count": room.participants.count(),
            "created_at": room.created_at.strftime("%Y-%m-%d %H:%M:%S")
        }

        # 执行解散操作
        room.delete()

        return JsonResponse({
            "message": "群聊已成功解散",
            "disbanded_room": room_info
        })

    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)

@csrf_exempt
def get_chatroom_messages(request):
    if request.method != "POST":
        return JsonResponse({"error": "仅支持 POST 请求"}, status=405)

    try:
        data = json.loads(request.body)
        room_id = data.get("room_id")
        user_id = data.get("user_id")  # ✅ 当前用户 ID
        limit = int(data.get("limit", 50))
        offset = int(data.get("offset", 0))

        if not room_id or not user_id:
            return JsonResponse({"error": "缺少 room_id 或 user_id"}, status=400)

        try:
            room = ChatRoom.objects.get(id=room_id)
            user = User.objects.get(id=user_id)
        except ChatRoom.DoesNotExist:
            return JsonResponse({"error": "群聊不存在"}, status=404)
        except User.DoesNotExist:
            return JsonResponse({"error": "用户不存在"}, status=404)

        # ✅ 判断用户是否在群聊中
        if not room.participants.filter(id=user.id).exists():
            return JsonResponse({"error": "你不是该群聊的成员，无法查看聊天记录"}, status=403)

        messages = room.messages.order_by('-timestamp')[offset:offset + limit]

        message_list = []
        for msg in messages:
            message_list.append({
                "id": msg.id,
                "sender_id": msg.sender.id,
                "sender_username": msg.sender.username,
                "message_type": msg.message_type,
                "content": msg.content,
                "media_url": msg.media_file.url if msg.media_file else None,
                "timestamp": msg.timestamp.strftime("%Y-%m-%d %H:%M:%S"),
            })

        return JsonResponse({
            "room_id": room.id,
            "room_name": room.name,
            "total_messages": room.messages.count(),
            "messages": message_list[::-1]  # 正序返回
        })

    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)

