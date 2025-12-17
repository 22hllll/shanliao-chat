from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from .models import User
import json

@csrf_exempt
def get_user_info(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body.decode('utf-8'))
            user_id = data.get('id')  # 改用 id

            if not user_id:
                return JsonResponse({'status': 'fail', 'msg': '用户ID不能为空'}, status=400)

            try:
                user = User.objects.get(id=user_id)
                user_info = {
                    'id': user.id,
                    'username': user.username,
                    'email': user.email,
                    'avatar': user.avatar.url if user.avatar else None,
                    'is_online': user.is_online,
                    'last_online': user.last_online,
                    'nickname': user.nickname,
                    'personal_message': user.personal_message,
                }
                return JsonResponse({'status': 'success', 'user': user_info}, status=200)
            except User.DoesNotExist:
                return JsonResponse({'status': 'fail', 'msg': '用户不存在'}, status=404)

        except json.JSONDecodeError:
            return JsonResponse({'status': 'fail', 'msg': '请求格式错误'}, status=400)

    return JsonResponse({'status': 'fail', 'msg': '仅支持 POST 请求'}, status=405)
