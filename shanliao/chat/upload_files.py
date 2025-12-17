from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse, FileResponse, Http404
from django.core.files.storage import default_storage
from django.core.files.base import ContentFile
from django.conf import settings
import os

@csrf_exempt
def upload_files(request):
    if request.method == 'POST' and request.FILES.get('file'):
        upload = request.FILES['file']
        file_path = default_storage.save(f'chat_media/{upload.name}', upload)
        file_url = f"/download_files/{upload.name}"
        return JsonResponse({'status': 'success', 'file_url': file_url})
    else:
        return JsonResponse({'status': 'fail', 'msg': '没有上传文件'}, status=400)

def download_files(request, filename):
    """
    安全地返回上传的文件内容（支持大文件）
    """
    file_path = os.path.join(settings.MEDIA_ROOT, 'chat_media', filename)

    if not os.path.exists(file_path):
        raise Http404("文件不存在")

    # 使用 FileResponse 让 Django 自动流式返回文件内容，避免 Content-Length 出错
    return FileResponse(open(file_path, 'rb'), as_attachment=True, filename=filename)