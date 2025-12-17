from django.db import models

class User(models.Model):
    username = models.CharField(max_length=150, unique=True, verbose_name="用户名")
    password = models.CharField(max_length=128, verbose_name="密码")  # 你需要自己加密存储密码
    email = models.EmailField(unique=True, verbose_name="邮箱")
    avatar = models.ImageField(upload_to='avatars/', null=True, blank=True, verbose_name="头像")
    is_online = models.BooleanField(default=False, verbose_name="在线状态")
    last_online = models.DateTimeField(null=True, blank=True, verbose_name="上次在线时间")
    nickname = models.CharField(max_length=50, null=True, blank=True, verbose_name="昵称")
    personal_message = models.CharField(max_length=255, null=True, blank=True, verbose_name="个人留言")

    def __str__(self):
        return self.username


class ChatRoom(models.Model):
    name = models.CharField(max_length=100, unique=True, verbose_name="群聊名称")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="创建时间")
    participants = models.ManyToManyField(User, related_name='chatrooms', verbose_name="群成员")

    creator = models.ForeignKey(User, on_delete=models.CASCADE, related_name='created_chatrooms', verbose_name="群主", null=True)

    def __str__(self):
        return self.name

class Message(models.Model):
    MESSAGE_TYPE_CHOICES = [
        ('text', '文本'),
        ('image', '图片'),
        ('video', '视频'),
        ('audio', '音频'),
        ('file', '文件'),
    ]

    chatroom = models.ForeignKey(ChatRoom, on_delete=models.CASCADE, related_name='messages', verbose_name="群聊")
    sender = models.ForeignKey(User, on_delete=models.CASCADE, related_name='messages', verbose_name="发送者")
    message_type = models.CharField(max_length=10, choices=MESSAGE_TYPE_CHOICES, default='text', verbose_name="消息类型")
    content = models.TextField(null=True, blank=True, verbose_name="文本内容")
    media_file = models.FileField(upload_to='chat_media/', null=True, blank=True, verbose_name="音视频文件")
    timestamp = models.DateTimeField(auto_now_add=True, verbose_name="发送时间")

    def __str__(self):
        return f"[{self.chatroom.name}] {self.sender.username}: {self.message_type} at {self.timestamp}"


class Friendship(models.Model):
    STATUS_CHOICES = [
        ('pending', '待确认'),   # 好友申请中
        ('accepted', '已通过'),  # 已成为好友
        ('blocked', '已拉黑'),   # 被拉黑
    ]

    from_user = models.ForeignKey(
        User,
        related_name='friendship_requests_sent',
        on_delete=models.CASCADE,
        verbose_name="发起者"
    )
    to_user = models.ForeignKey(
        User,
        related_name='friendship_requests_received',
        on_delete=models.CASCADE,
        verbose_name="接收者"
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="申请时间")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending', verbose_name="状态")

    class Meta:
        unique_together = ('from_user', 'to_user')  # 防止重复申请
        verbose_name = "好友关系"
        verbose_name_plural = "好友关系"

    def __str__(self):
        return f"{self.from_user.username} -> {self.to_user.username} ({self.status})"

        # ✅ 添加这个方法在类的末尾

    @classmethod
    def are_friends(cls, user1_id, user2_id):
        if user1_id == user2_id:
            return True
        # 拉黑即禁止
        if cls.objects.filter(
                from_user_id=user1_id,
                to_user_id=user2_id,
                status='blocked'
        ).exists() or cls.objects.filter(
            from_user_id=user2_id,
            to_user_id=user1_id,
            status='blocked'
        ).exists():
            return False

        # 双向 accepted 才认为是好友
        return cls.objects.filter(
            from_user_id=user1_id,
            to_user_id=user2_id,
            status='accepted'
        ).exists() and cls.objects.filter(
            from_user_id=user2_id,
            to_user_id=user1_id,
            status='accepted'
        ).exists()

class PrivateMessage(models.Model):
    MESSAGE_TYPE_CHOICES = [
        ('text', '文本'),
        ('audio', '音频'),
        ('video', '视频'),
    ]

    sender = models.ForeignKey(User, on_delete=models.CASCADE, related_name='private_messages_sent', verbose_name="发送者")
    receiver = models.ForeignKey(User, on_delete=models.CASCADE, related_name='private_messages_received', verbose_name="接收者")
    message_type = models.CharField(max_length=10, choices=MESSAGE_TYPE_CHOICES, default='text', verbose_name="消息类型")
    content = models.TextField(null=True, blank=True, verbose_name="文本内容")
    media_file = models.FileField(upload_to='private_media/', null=True, blank=True, verbose_name="音视频文件")
    timestamp = models.DateTimeField(auto_now_add=True, verbose_name="发送时间")
    is_read = models.BooleanField(default=False, verbose_name="是否已读")

    def __str__(self):
        return f"{self.sender.username} -> {self.receiver.username} [{self.message_type}]"
