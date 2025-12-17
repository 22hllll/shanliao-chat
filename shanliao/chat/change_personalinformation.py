from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth.hashers import check_password, make_password
from .models import User
import json


@csrf_exempt
def change_password(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body.decode('utf-8'))
            user_id = data.get('id')  # 改为 id
            old_password = data.get('old_password')
            new_password = data.get('new_password')
            email = data.get('email')

            if not all([user_id, old_password, new_password, email]):
                return JsonResponse({'status': 'fail', 'msg': '所有字段不能为空'}, status=400)

            try:
                user = User.objects.get(id=user_id, email=email)
            except User.DoesNotExist:
                return JsonResponse({'status': 'fail', 'msg': '用户不存在或邮箱不匹配'}, status=404)

            if not check_password(old_password, user.password):
                return JsonResponse({'status': 'fail', 'msg': '原密码错误'}, status=401)

            user.password = make_password(new_password)
            user.save()

            return JsonResponse({'status': 'success', 'msg': '密码修改成功'})

        except Exception as e:
            return JsonResponse({'status': 'fail', 'msg': f'服务器错误: {str(e)}'}, status=500)

    return JsonResponse({'status': 'fail', 'msg': '只支持POST请求'}, status=405)


@csrf_exempt
def change_avatar(request):
    if request.method == 'POST':
        user_id = request.POST.get('id')  # 改为 id
        avatar_file = request.FILES.get('avatar')

        if not user_id or not avatar_file:
            return JsonResponse({'status': 'fail', 'msg': '用户ID或头像文件缺失'}, status=400)

        try:
            user = User.objects.get(id=user_id)
        except User.DoesNotExist:
            return JsonResponse({'status': 'fail', 'msg': '用户不存在'}, status=404)

        user.avatar.save(avatar_file.name, avatar_file, save=True)

        return JsonResponse({'status': 'success', 'msg': '头像更新成功', 'avatar_url': user.avatar.url})

    return JsonResponse({'status': 'fail', 'msg': '仅支持POST请求'}, status=405)


@csrf_exempt
def change_nickname(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body.decode('utf-8'))
            user_id = data.get('id')  # 改为 id
            new_nickname = data.get('nickname')

            if not user_id or not new_nickname:
                return JsonResponse({'status': 'fail', 'msg': '用户ID和昵称不能为空'}, status=400)

            try:
                user = User.objects.get(id=user_id)
            except User.DoesNotExist:
                return JsonResponse({'status': 'fail', 'msg': '用户不存在'}, status=404)

            user.nickname = new_nickname
            user.save()

            return JsonResponse({'status': 'success', 'msg': '昵称修改成功', 'nickname': user.nickname})

        except Exception as e:
            return JsonResponse({'status': 'fail', 'msg': f'服务器错误: {str(e)}'}, status=500)

    return JsonResponse({'status': 'fail', 'msg': '只支持POST请求'}, status=405)


@csrf_exempt
def change_personal_message(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body.decode('utf-8'))
            user_id = data.get('id')  # 改为 id
            new_message = data.get('personal_message')

            if not user_id or new_message is None:
                return JsonResponse({'status': 'fail', 'msg': '用户ID和个人留言不能为空'}, status=400)

            try:
                user = User.objects.get(id=user_id)
            except User.DoesNotExist:
                return JsonResponse({'status': 'fail', 'msg': '用户不存在'}, status=404)

            user.personal_message = new_message
            user.save()

            return JsonResponse({'status': 'success', 'msg': '个人留言修改成功', 'personal_message': user.personal_message})

        except Exception as e:
            return JsonResponse({'status': 'fail', 'msg': f'服务器错误: {str(e)}'}, status=500)

    return JsonResponse({'status': 'fail', 'msg': '只支持POST请求'}, status=405)
