from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth.hashers import make_password
from django.core.cache import cache
from .models import User
import json

@csrf_exempt
def register_user(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body.decode('utf-8'))
            username = data.get('username')
            password = data.get('password')
            email = data.get('email')
            code = data.get('code')  # ⬅️ 新增：验证码字段

            # ✅ 1. 检查基本字段
            if not all([username, password, email, code]):
                return JsonResponse({'status': 'fail', 'msg': '用户名、密码、邮箱和验证码不能为空'}, status=400)

            # ✅ 2. 检查用户名是否重复
            if User.objects.filter(username=username).exists():
                return JsonResponse({'status': 'fail', 'msg': '用户名已存在'}, status=400)

            # ✅ 3. 检查邮箱是否重复
            if User.objects.filter(email=email).exists():
                return JsonResponse({'status': 'fail', 'msg': '该邮箱已被注册'}, status=400)

            # ✅ 4. 校验验证码
            cached_code = cache.get(f"email_code:{email}")
            if not cached_code:
                return JsonResponse({'status': 'fail', 'msg': '验证码已过期或未发送'}, status=400)

            if code != cached_code:
                return JsonResponse({'status': 'fail', 'msg': '验证码错误'}, status=400)

            # ✅ 5. 验证通过，创建用户
            encrypted_password = make_password(password)
            user = User(username=username, password=encrypted_password, email=email)
            user.save()

            # 删除验证码缓存
            cache.delete(f"email_code:{email}")

            return JsonResponse({'status': 'success', 'msg': '注册成功'})

        except json.JSONDecodeError:
            return JsonResponse({'status': 'fail', 'msg': '请求格式错误'}, status=400)
        except Exception as e:
            return JsonResponse({'status': 'fail', 'msg': f'注册失败: {str(e)}'}, status=500)

    return JsonResponse({'status': 'fail', 'msg': '仅支持 POST 请求'}, status=405)
