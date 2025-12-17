# views.py
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth.hashers import check_password
from django.utils.timezone import now
from .models import User
import json

@csrf_exempt
def login_user(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body.decode('utf-8'))
            username = data.get('username')
            password = data.get('password')

            if not username or not password:
                return JsonResponse({'status': 'fail', 'msg': '用户名和密码不能为空'}, status=400)

            try:
                user = User.objects.get(username=username)
            except User.DoesNotExist:
                return JsonResponse({'status': 'fail', 'msg': '用户不存在'}, status=404)

            if not check_password(password, user.password):
                return JsonResponse({'status': 'fail', 'msg': '密码错误'}, status=401)

            # 修改用户在线状态和上次登录时间
            user.last_online = now()
            user.save()

            return JsonResponse({
                'status': 'success',
                'msg': '登录成功',
                'user_id': user.id,
                'username': user.username,
                'avatar': user.avatar.url if user.avatar else None,
                'last_online': user.last_online
            })

        except Exception as e:
            return JsonResponse({'status': 'fail', 'msg': f'登录失败: {str(e)}'}, status=500)

    return JsonResponse({'status': 'fail', 'msg': '只支持POST请求'}, status=405)
