from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.core.paginator import Paginator
from django.utils.timezone import localtime
import json

from .models import PrivateMessage, Friendship, User


@csrf_exempt
def get_private_chat_history(request):
    if request.method != 'POST':
        return JsonResponse({'error': '仅支持POST请求'}, status=405)

    try:
        data = json.loads(request.body.decode('utf-8'))
        user_id = int(data.get('user_id'))
        friend_id = int(data.get('friend_id'))
        page = int(data.get('page', 1))
        page_size = int(data.get('page_size', 100))
    except Exception as e:
        return JsonResponse({'error': '请求参数错误', 'detail': str(e)}, status=400)

    # 是否是好友（双向已接受）
    if not Friendship.are_friends(user_id, friend_id):
        return JsonResponse({'error': '你们尚未成为好友'}, status=403)

    # 查询聊天记录（任意一方发出的）
    messages = PrivateMessage.objects.filter(
        sender_id__in=[user_id, friend_id],
        receiver_id__in=[user_id, friend_id]
    ).order_by('timestamp')

    paginator = Paginator(messages, page_size)
    page_obj = paginator.get_page(page)

    result = []
    for msg in page_obj:
        result.append({
            'id': msg.id,
            'sender_id': msg.sender_id,
            'receiver_id': msg.receiver_id,
            'message_type': msg.message_type,
            'content': msg.content,
            'media_url': msg.media_file.url if msg.media_file else None,
            'timestamp': localtime(msg.timestamp).strftime('%Y-%m-%d %H:%M:%S'),
            'is_read': msg.is_read
        })

    return JsonResponse({
        'messages': result,
        'total_pages': paginator.num_pages,
        'current_page': page_obj.number
    }, status=200)

@csrf_exempt
def mark_messages_as_read(request):
    if request.method != 'POST':
        return JsonResponse({'error': '仅支持POST请求'}, status=405)

    try:
        data = json.loads(request.body.decode('utf-8'))
        user_id = int(data.get('user_id'))
        friend_id = int(data.get('friend_id'))
        message_ids = data.get('message_ids', [])  # 需要标记已读的消息ID列表
    except Exception as e:
        return JsonResponse({'error': '请求参数错误', 'detail': str(e)}, status=400)

    if not message_ids or not isinstance(message_ids, list):
        return JsonResponse({'error': 'message_ids 必须是非空列表'}, status=400)

    # 只更新接收者是当前用户，且发送者是好友的消息，避免乱改
    updated_count = PrivateMessage.objects.filter(
        id__in=message_ids,
        receiver_id=user_id,
        sender_id=friend_id,
        is_read=False
    ).update(is_read=True)

    return JsonResponse({
        'updated_count': updated_count,
        'message': f'成功将 {updated_count} 条消息标记为已读'
    }, status=200)