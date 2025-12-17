from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse
from django.db.models import Q
import json
from .models import Friendship

@csrf_exempt
def block_friends(request):
    if request.method != 'POST':
        return JsonResponse({'status': 'fail', 'message': '仅支持 POST 请求'}, status=405)

    try:
        data = json.loads(request.body)
        from_user_id = data.get('from_user_id')
        to_user_id = data.get('to_user_id')

        if not from_user_id or not to_user_id:
            return JsonResponse({'status': 'fail', 'message': '参数缺失'}, status=400)

        if from_user_id == to_user_id:
            return JsonResponse({'status': 'fail', 'message': '不能拉黑自己'}, status=400)

        # 查找是否已有该方向的记录
        relation = Friendship.objects.filter(from_user_id=from_user_id, to_user_id=to_user_id).first()

        if relation:
            relation.status = 'blocked'
            relation.save()
            return JsonResponse({'status': 'success', 'message': '已拉黑用户（更新记录）'})
        else:
            Friendship.objects.create(
                from_user_id=from_user_id,
                to_user_id=to_user_id,
                status='blocked'
            )
            return JsonResponse({'status': 'success', 'message': '已拉黑用户（新建记录）'})

    except Exception as e:
        return JsonResponse({'status': 'fail', 'message': str(e)}, status=500)



@csrf_exempt
def unblock_friends(request):
    if request.method != 'POST':
        return JsonResponse({'status': 'fail', 'message': '仅支持 POST 请求'}, status=405)

    try:
        data = json.loads(request.body)
        from_user_id = data.get('from_user_id')
        to_user_id = data.get('to_user_id')

        if not from_user_id or not to_user_id:
            return JsonResponse({'status': 'fail', 'message': '参数缺失'}, status=400)

        if from_user_id == to_user_id:
            return JsonResponse({'status': 'fail', 'message': '不能对自己操作'}, status=400)

        # 找到当前用户主动拉黑对方的记录
        relation = Friendship.objects.filter(
            from_user_id=from_user_id,
            to_user_id=to_user_id,
            status='blocked'
        ).first()

        if not relation:
            return JsonResponse({'status': 'fail', 'message': '未找到拉黑记录'}, status=404)

        # 检查对方是否曾添加我为好友（并且状态为 accepted）
        reverse_friend = Friendship.objects.filter(
            from_user_id=to_user_id,
            to_user_id=from_user_id,
            status='accepted'
        ).first()

        if reverse_friend:
            # 若对方仍是好友，我们恢复好友状态
            relation.status = 'accepted'
            relation.save()
            return JsonResponse({'status': 'success', 'message': '已解除拉黑，恢复为好友关系'})
        else:
            # 否则直接删除拉黑记录
            relation.delete()
            return JsonResponse({'status': 'success', 'message': '已解除拉黑，未恢复好友关系'})

    except Exception as e:
        return JsonResponse({'status': 'fail', 'message': str(e)}, status=500)
