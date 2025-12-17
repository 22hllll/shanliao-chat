<template> 
  <div class="blocked-container">
    <!-- 返回按钮 -->
    <button class="back-btn" @click="goBack">← 返回</button>

    <h2>已拉黑好友列表</h2>
    <div v-if="blocked.length === 0">暂无已拉黑好友</div>
    <ul class="blocked-list">
      <li v-for="u in blocked" :key="u.id" class="blocked-item">
        <img :src="getAvatar(u.avatar)" class="avatar" alt="头像" />
        <div class="info">
          <p><strong>{{ u.nickname || u.username }}</strong></p>
          <p class="user-id">ID: {{ u.id }}</p>
        </div>
        <button class="unblock-btn" @click="unblock(u)">取消拉黑</button>
      </li>
    </ul>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue';
import { useRouter } from 'vue-router';
import { getFriends, unblockFriend } from '@/services/user';

const router = useRouter();
const blocked = ref([]);
const baseURL = import.meta.env.VITE_API_BASE;
const userId = localStorage.getItem('userId');

// ✅ 定义 emit，用于通知父组件更新状态
const emit = defineEmits(['update-friend-status']);

// 返回上一级
function goBack() {
  if (window.history.length > 1) router.back();
  else router.push('/comm');
}

// 获取拉黑列表
async function fetchBlocked() {
  try {
    const res = await getFriends({ id: userId });
    if (res.data.status === 'success') {
      blocked.value = res.data.blocked || [];
    } else {
      alert(res.data.msg || '获取已拉黑列表失败');
    }
  } catch (e) {
    console.error('请求失败', e);
    alert('获取已拉黑列表失败');
  }
}

onMounted(fetchBlocked);

// 获取头像
function getAvatar(path) {
  return path ? baseURL + path : '/default-avatar.png';
}

// 取消拉黑好友
async function unblock(f) {
  const fromId = localStorage.getItem('userId');
  const toId = f.id;
  
  if (!fromId || !toId) {
    alert('无效的用户ID');
    return;
  }

  try {
    const res = await unblockFriend(fromId, toId);
    if (res.data.status === 'success') {
      alert(res.data.message || `已取消拉黑 ${f.nickname || f.username}`);
      
      // ✅ 刷新已拉黑列表，保证状态一致
      await fetchBlocked();

      // ✅ 通知父组件/ChatWindow 更新好友状态
      emit('update-friend-status', f.id, false);
    } else {
      alert(res.data.message || '取消拉黑失败，请稍后重试');
    }
  } catch (e) {
    console.error('取消拉黑失败', e);
    alert('网络错误，无法取消拉黑');
  }
}
</script>

<style scoped>
.blocked-container {
  padding: 1.5rem;
  position: relative;
}
.back-btn {
  position: absolute;
  top: 1rem;
  left: 1rem;
  background: none;
  border: none;
  font-size: 1rem;
  font-weight: bold;
  cursor: pointer;
  color: #4f86f7;
}
.back-btn:hover {
  text-decoration: underline;
}
.blocked-list {
  list-style: none;
  padding: 0;
  margin-top: 2.5rem;
}
.blocked-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 1rem;
  border: 1px solid #ccc;
  border-radius: 8px;
  margin-bottom: 1rem;
}
.avatar {
  width: 48px;
  height: 48px;
  border-radius: 50%;
}
.info {
  flex: 1;
}
.user-id {
  font-size: 0.85rem;
  color: #666;
}
.unblock-btn {
  background: #e53e3e;
  color: #fff;
  border: none;
  padding: 0.4rem 0.8rem;
  border-radius: 6px;
  cursor: pointer;
}
.unblock-btn:hover {
  background: #c53030;
}
</style>
