from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from .models import Friendship, User
from django.db.models import Q
import json

@csrf_exempt
def get_friends_and_blocked(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            user_id = data.get('id')

            if not user_id:
                return JsonResponse({'status': 'fail', 'message': '缺少 user_id'}, status=400)

            # 已通过的好友（双向，任意一边from_user或to_user是user_id）
            friendships = Friendship.objects.filter(
                Q(from_user_id=user_id) | Q(to_user_id=user_id),
                status='accepted'
            )

            friend_ids = set()
            for f in friendships:
                if f.from_user_id == user_id:
                    friend_ids.add(f.to_user_id)
                else:
                    friend_ids.add(f.from_user_id)

            friends = User.objects.filter(id__in=friend_ids)

            # 拉黑的用户，只返回当前用户“主动拉黑”的用户（from_user=user_id，status='blocked'）
            blocked_friendships = Friendship.objects.filter(
                from_user_id=user_id,
                status='blocked'
            )
            blocked_ids = blocked_friendships.values_list('to_user_id', flat=True)
            blocked_users = User.objects.filter(id__in=blocked_ids)

            # 组装好友数据
            friends_data = [{
                'id': friend.id,
                'username': friend.username,
                'nickname': friend.nickname,
                'avatar': friend.avatar.url if friend.avatar else None,
                'personal_message': friend.personal_message,
                'is_online': friend.is_online
            } for friend in friends]

            # 组装拉黑数据
            blocked_data = [{
                'id': user.id,
                'username': user.username,
                'nickname': user.nickname,
                'avatar': user.avatar.url if user.avatar else None,
                'personal_message': user.personal_message,
                'is_online': user.is_online
            } for user in blocked_users]

            return JsonResponse({
                'status': 'success',
                'friends': friends_data,
                'blocked': blocked_data
            })

        except Exception as e:
            return JsonResponse({'status': 'fail', 'message': str(e)}, status=500)

    return JsonResponse({'status': 'fail', 'message': '仅支持 POST 请求'}, status=405)
