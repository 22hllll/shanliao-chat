
from django.views.decorators.csrf import csrf_exempt
from django.core.cache import cache
from django.core.mail import send_mail
from django.http import JsonResponse
from .models import User
import json
import random

@csrf_exempt
def send_email_code(request):
    if request.method != 'POST':
        return JsonResponse({'status': 'fail', 'msg': '仅支持 POST 请求'}, status=405)

    try:
        data = json.loads(request.body)
        email = data.get('email')
        if not email:
            return JsonResponse({'status': 'fail', 'msg': '邮箱不能为空'}, status=400)

        # 频率限制：60秒内不能重复发送
        if cache.get(f"send_flag:{email}"):
            return JsonResponse({'status': 'fail', 'msg': '验证码已发送，请稍后再试（1分钟内只能发送一次）'}, status=429)

        # 限制1小时最多发送5次
        send_count_key = f"email_send_count:{email}"
        send_count = cache.get(send_count_key) or 0
        if send_count >= 5:
            return JsonResponse({'status': 'fail', 'msg': '发送次数过多，请1小时后再试'}, status=429)

        # ✅ 生成验证码并发送邮件
        code = str(random.randint(100000, 999999))
        cache.set(f"email_code:{email}", code, timeout=300)  # 验证码5分钟有效
        cache.set(f"send_flag:{email}", 1, timeout=60)  # 60秒防重复
        cache.set(send_count_key, send_count + 1, timeout=3600)  # 累计发送次数（1小时过期）

        send_mail(
            subject='绑定邮箱验证码',
            message=f'你的验证码是：{code}，5分钟内有效。',
            from_email=None,  # 使用 settings.DEFAULT_FROM_EMAIL
            recipient_list=[email],
        )

        return JsonResponse({'status': 'ok', 'msg': '验证码已发送，请查收邮箱'})

    except json.JSONDecodeError:
        return JsonResponse({'status': 'fail', 'msg': '请求格式错误'}, status=400)
    except Exception as e:
        return JsonResponse({'status': 'fail', 'msg': f'发送失败：{str(e)}'}, status=500)


@csrf_exempt
def verify_email_code(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        email = data.get('email')
        code = data.get('code')
        user_id = data.get('user_id')

        if not all([email, code, user_id]):
            return JsonResponse({'status': 'fail', 'msg': '缺少参数'}, status=400)

        cached_code = cache.get(f"email_code:{email}")
        if not cached_code:
            return JsonResponse({'status': 'fail', 'msg': '验证码已过期或无效'}, status=400)

        if code != cached_code:
            return JsonResponse({'status': 'fail', 'msg': '验证码错误'}, status=400)

        try:
            user = User.objects.get(id=user_id)
            user.email = email
            user.save()
            cache.delete(f"email_code:{email}")
            return JsonResponse({'status': 'ok', 'msg': '邮箱绑定成功'})
        except User.DoesNotExist:
            return JsonResponse({'status': 'fail', 'msg': '用户不存在'}, status=404)

@csrf_exempt
def check_user_email_match(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            user_id = data.get('user_id')
            email = data.get('email')

            if not all([user_id, email]):
                return JsonResponse({'status': 'fail', 'msg': 'user_id 和 email 都不能为空'}, status=400)

            try:
                user = User.objects.get(id=user_id)
                if user.email == email:
                    return JsonResponse({'status': 'ok', 'msg': '邮箱匹配'})
                else:
                    return JsonResponse({'status': 'fail', 'msg': '邮箱不匹配'}, status=200)
            except User.DoesNotExist:
                return JsonResponse({'status': 'fail', 'msg': '用户不存在'}, status=404)
        except json.JSONDecodeError:
            return JsonResponse({'status': 'fail', 'msg': '请求格式错误'}, status=400)
    else:
        return JsonResponse({'status': 'fail', 'msg': '仅支持 POST 请求'}, status=405)
