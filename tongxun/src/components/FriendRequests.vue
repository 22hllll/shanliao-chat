<template>
  <div class="requests-container">
    <!-- 返回按钮 -->
    <button class="back-btn" @click="goBack">← 返回</button>
    <h2>好友申请</h2>
    <div v-if="requests.length === 0">暂无好友申请</div>
    <ul class="request-list">
      <li v-for="req in requests" :key="req.id" class="request-item">
        <img :src="getAvatar(req.avatar)" class="avatar" alt="头像" />
        <div class="info">
          <p><strong>昵称：{{ req.nickname || req.username }}</strong></p>
          <p class="user-id">ID: {{ req.id }}</p>
          <p class="msg">{{ req.personal_message || '这个人很懒，没有签名~' }}</p>
          <p class="time">申请时间：{{ req.request_time }}</p>
        </div>
        <div class="actions">
          <button @click="acceptRequest(req.id)">通过</button>
          <button @click="rejectRequest(req.id)">拒绝</button>
        </div>
      </li>
    </ul>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue';
import { getFriendRequests, acceptFriendRequest, rejectFriendRequest } from '@/services/user';
import { useRouter } from 'vue-router';

const router = useRouter();
// 申请列表存储
const requests = ref([]);
// 头像的基本 URL
const baseURL = 'https://101972498yahu.vicp.fun';

// 当前登录用户 ID
const userId = localStorage.getItem('userId');

// 返回按钮逻辑
function goBack() {
  if (window.history.length > 1) {
    router.back();
  } else {
    router.push('/comm'); // 或改成你的主页路由
  }
}

// 获取好友申请列表
onMounted(async () => {
  try {
    const res = await getFriendRequests(userId);
    if (res.data.status === 'success') {
      requests.value = res.data.requests;
    } else {
      alert(res.data.msg || '获取好友申请失败');
    }
  } catch (e) {
    console.error('请求失败', e);
    alert('获取好友申请失败');
  }
});

// 获取头像链接
function getAvatar(avatarPath) {
  return avatarPath ? baseURL + avatarPath : '/default-avatar.png';
}

// 同意好友申请
async function acceptRequest(fromId) {
  try {
    const res = await acceptFriendRequest(fromId, userId);
    if (res.data.status === 'success') {
      // 从列表中移除已接受的申请
      requests.value = requests.value.filter(r => r.id !== fromId);
      alert('已通过好友申请');
    } else {
      alert(res.data.message || '操作失败');
    }
  } catch (e) {
    console.error('操作失败', e);
    alert('操作失败，请稍后重试');
  }
}

// 拒绝好友申请
async function rejectRequest(fromId) {
  try {
    const res = await rejectFriendRequest(fromId, userId);
    if (res.data.status === 'success') {
      // 从列表中移除已拒绝的申请
      requests.value = requests.value.filter(r => r.id !== fromId);
      alert('已拒绝好友申请');
    } else {
      alert(res.data.message || '操作失败');
    }
  } catch (e) {
    console.error('操作失败', e);
    alert('操作失败，请稍后重试');
  }
}
</script>

<style scoped>
.requests-container {
  padding: 1.5rem;
}
.request-list {
  list-style: none;
  padding: 0;
  margin: 0;
}
.request-item {
  display: flex;
  gap: 12px;
  padding: 1rem;
  border: 1px solid #ccc;
  border-radius: 10px;
  margin-bottom: 1rem;
  align-items: center;
}
.avatar {
  width: 48px;
  height: 48px;
  border-radius: 50%;
}

.back-btn {
  background: none;
  border: none;
  font-size: 1rem;
  font-weight: bold;
  cursor: pointer;
  color: #4f86f7;
  margin-bottom: 1rem;
}
.back-btn:hover {
  text-decoration: underline;
}
.user-id {
  font-size: 0.85rem;
  color: #888;
}

.info {
  flex: 1;
}
.msg {
  font-size: 0.85rem;
  color: #555;
}
.time {
  font-size: 0.75rem;
  color: #888;
  margin-top: 4px;
}
.actions button {
  margin-left: 8px;
  background: #4f86f7;
  border: none;
  color: white;
  padding: 0.4rem 0.8rem;
  border-radius: 6px;
  cursor: pointer;
}
.actions button:hover {
  background: #3b6fd1;
}
</style>
