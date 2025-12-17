from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from .models import User, Friendship
import json
from django.db.models import Q
from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync
from .consumers import user_channel_map  # 导入你的在线用户映射

@csrf_exempt
def add_friends(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            from_user_id = data.get('from_user_id')
            to_user_id = data.get('to_user_id')

            if from_user_id == to_user_id:
                return JsonResponse({'status': 'fail', 'message': '不能添加自己为好友'}, status=400)

            from_user = User.objects.get(id=from_user_id)
            to_user = User.objects.get(id=to_user_id)

            # ✅ 检查是否存在拉黑关系（任意方向）
            blocked = Friendship.objects.filter(
                Q(from_user=from_user, to_user=to_user, status='blocked') |
                Q(from_user=to_user, to_user=from_user, status='blocked')
            ).first()

            if blocked:
                blocker = blocked.from_user.username
                blockee = blocked.to_user.username
                return JsonResponse({
                    'status': 'fail',
                    'message': f'无法添加好友，{blocker} 已拉黑 {blockee}'
                }, status=403)

            # ✅ 检查是否已有申请记录
            friendship, created = Friendship.objects.get_or_create(
                from_user=from_user,
                to_user=to_user,
                defaults={'status': 'pending'}
            )

            if not created:
                return JsonResponse({'status': 'fail', 'message': f'好友申请已存在，当前状态：{friendship.status}'}, status=400)

            # ✅ WebSocket 推送
            channel_layer = get_channel_layer()
            to_user_channel = user_channel_map.get(str(to_user_id))
            if to_user_channel:
                async_to_sync(channel_layer.send)(to_user_channel, {
                    'type': 'notify_friend_request',
                    'from_user_id': from_user.id,
                    'nickname': from_user.nickname or from_user.username
                })

            return JsonResponse({'status': 'success', 'message': '好友申请已发送'})

        except User.DoesNotExist:
            return JsonResponse({'status': 'fail', 'message': '用户不存在'}, status=404)
        except Exception as e:
            return JsonResponse({'status': 'fail', 'message': str(e)}, status=500)
    else:
        return JsonResponse({'status': 'fail', 'message': '仅支持 POST 请求'}, status=405)

@csrf_exempt
def accept_friends(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            from_user_id = data.get('from_user_id')
            to_user_id = data.get('to_user_id')

            friendship = Friendship.objects.get(
                from_user_id=from_user_id,
                to_user_id=to_user_id,
                status='pending'
            )

            friendship.status = 'accepted'
            friendship.save()

            # 可选：创建反向好友关系（如果你想让关系是对称的）
            Friendship.objects.get_or_create(
                from_user_id=to_user_id,
                to_user_id=from_user_id,
                defaults={'status': 'accepted'}
            )

            return JsonResponse({'status': 'success', 'message': '已接受好友申请'})

        except Friendship.DoesNotExist:
            return JsonResponse({'status': 'fail', 'message': '未找到好友申请或已处理'}, status=404)
        except Exception as e:
            return JsonResponse({'status': 'fail', 'message': str(e)}, status=500)
    else:
        return JsonResponse({'status': 'fail', 'message': '仅支持 POST 请求'}, status=405)

@csrf_exempt
def get_friend_requests(request):
    if request.method != 'POST':
        return JsonResponse({'status': 'fail', 'message': '仅支持 POST 请求'}, status=405)

    try:
        data = json.loads(request.body)
        user_id = data.get('user_id')

        if not user_id:
            return JsonResponse({'status': 'fail', 'message': '缺少 user_id'}, status=400)

        # 找出别人向我发起的、待确认的好友请求
        requests = Friendship.objects.filter(
            to_user_id=user_id,
            status='pending'
        ).select_related('from_user')

        result = []
        for req in requests:
            from_user = req.from_user
            result.append({
                'id': from_user.id,
                'username': from_user.username,
                'nickname': from_user.nickname,
                'avatar': from_user.avatar.url if from_user.avatar else None,
                'personal_message': from_user.personal_message,
                'request_time': req.created_at.strftime('%Y-%m-%d %H:%M:%S')
            })

        return JsonResponse({'status': 'success', 'requests': result})

    except Exception as e:
        return JsonResponse({'status': 'fail', 'message': str(e)}, status=500)


@csrf_exempt
def reject_friends(request):
    if request.method != 'POST':
        return JsonResponse({'status': 'fail', 'message': '仅支持 POST 请求'}, status=405)

    try:
        data = json.loads(request.body)
        from_user_id = data.get('from_user_id')  # 发起者 A
        to_user_id = data.get('to_user_id')      # 接收者 B（自己）

        if not from_user_id or not to_user_id:
            return JsonResponse({'status': 'fail', 'message': '参数缺失'}, status=400)

        if from_user_id == to_user_id:
            return JsonResponse({'status': 'fail', 'message': '不能拒绝自己'}, status=400)

        # 查找待确认的好友申请记录
        friendship = Friendship.objects.filter(
            from_user_id=from_user_id,
            to_user_id=to_user_id,
            status='pending'
        ).first()

        if not friendship:
            return JsonResponse({'status': 'fail', 'message': '未找到待确认的好友请求'}, status=404)

        # 删除申请记录表示拒绝
        friendship.delete()

        return JsonResponse({'status': 'success', 'message': '好友请求已拒绝'})

    except Exception as e:
        return JsonResponse({'status': 'fail', 'message': str(e)}, status=500)

@csrf_exempt
def delete_friends(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            from_user_id = data.get('from_user_id')
            to_user_id = data.get('to_user_id')

            if from_user_id == to_user_id:
                return JsonResponse({'status': 'fail', 'message': '不能删除自己'}, status=400)

            # 查找双方的好友关系（状态为 'accepted'）
            friendship1 = Friendship.objects.filter(from_user_id=from_user_id, to_user_id=to_user_id, status='accepted').first()
            friendship2 = Friendship.objects.filter(from_user_id=to_user_id, to_user_id=from_user_id, status='accepted').first()

            if not friendship1 or not friendship2:
                return JsonResponse({'status': 'fail', 'message': '你们不是好友，无法删除'}, status=404)

            # 删除双方的 'accepted' 好友关系
            friendship1.delete()
            friendship2.delete()

            return JsonResponse({'status': 'success', 'message': '好友已删除'})

        except Exception as e:
            return JsonResponse({'status': 'fail', 'message': str(e)}, status=500)
    else:
        return JsonResponse({'status': 'fail', 'message': '仅支持 POST 请求'}, status=405)