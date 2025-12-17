<template>
  <div class="profile-container">
    <div class="profile-card">
      <!-- 返回按钮 -->
      <!-- 仅在查看他人主页时显示返回按钮 -->
      <button v-if="!isSelf" class="back-btn" @click="goBack">← 返回</button>

    
      <!-- 头像 -->
      <img class="avatar" :src="user.avatarUrl" alt="avatar" />

      <!-- 昵称 & 用户名 -->
      <h2>{{ user.nickname }}</h2>
      <p class="username">@{{ user.username }}</p>


      <!-- 个性签名 -->
      <div class="signature">
        <ul>
          <li><strong>个性签名:</strong> {{ user.signature }}</li>
        </ul>
        <button v-if="isSelf" @click="editSignature">编辑</button>
      </div>

      <!-- 额外信息 -->
      <ul class="info-list">
        <li><strong>用户ID:</strong> {{ user.user_id }}</li>
        <li><strong>Email:</strong> {{ user.email }}</li>
        <li><strong>状态:</strong> {{ user.status }}</li>
      </ul>

      <!-- 操作按钮 -->
      <div class="actions" v-if="isSelf">
        <button @click="changeAvatar">修改头像</button>
        <button @click="changeNickname">修改昵称</button>
        <button @click="changePassword">修改密码</button>
      </div>

      <!-- 文件选择（隐藏） -->
      <input
        type="file"
        ref="fileInput"
        accept="image/*"
        style="display: none"
        @change="handleAvatarUpload"
        v-if="isSelf"
      />

      <button v-if="isSelf" @click="logout" class="logout-btn">退出登录</button>
    </div>

    <!-- 修改密码弹窗 -->
    <div class="modal" v-if="showPasswordModal">
      <div class="modal-content">
        <h3>修改密码</h3>
        <input type="password" v-model="password.old" placeholder="旧密码" />
        <input type="password" v-model="password.new" placeholder="新密码" />
        <div class="modal-buttons">
          <button @click="submitPasswordChange">确认</button>
          <button @click="showPasswordModal = false">取消</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue';
import { useRoute, useRouter } from 'vue-router'; // 加上 useRouter
import {
  getUserInfo,
  updateNickname,
  updatePassword,
  updateBio,
  updateAvatar
} from '@/services/user';

const route = useRoute();
const router = useRouter();   // 添加这一行
const isSelf = ref(true);

const user = ref({
  avatarUrl: '',
  username: '',
  nickname: '',
  email: '',
  status: '',
  signature: '',
  user_id: ''
});

function goBack() {
  router.back(); // 或 router.push('/chat') 指定页面
}

const fileInput = ref(null);
const showPasswordModal = ref(false);
const password = ref({ old: '', new: '' });

onMounted(async () => {
  const loggedInId = Number(localStorage.getItem('userId'));
  const routeId = route.query.id ? Number(route.query.id) : loggedInId;
  isSelf.value = loggedInId === routeId;

  try {
    const res = await getUserInfo(routeId);
    if (res.data.status !== 'success') {
      alert(res.data.msg || '用户不存在或未登录');
      logout();
      return;
    }

    const {
      id: user_id,
      username: accountName,
      nickname: nickName,
      avatar,
      last_online,
      email,
      personal_message
    } = res.data.user;

    const baseURL = import.meta.env.VITE_API_BASE;
    user.value.user_id = user_id;
    user.value.username = accountName;
    user.value.nickname = nickName || accountName;
    user.value.avatarUrl  = avatar ? baseURL + avatar : '';
    user.value.status = last_online || '';
    user.value.email = email || '';
    user.value.signature = personal_message || '';

  } catch (err) {
    console.error('获取用户信息失败', err);
    alert('获取用户信息失败');
    logout();
  }
});

const logout = () => {
  localStorage.clear();
  window.location.href = '/login';
};

const changeAvatar = () => {
  fileInput.value.click();
};

const handleAvatarUpload = async (event) => {
  const file = event.target.files[0];
  if (!file) return;

  const userId = localStorage.getItem('userId');
  const formData = new FormData();
  formData.append('id', userId);
  formData.append('avatar', file);

  try {
    const res = await updateAvatar(formData);
    if (res.status === 200 && res.data.status === 'success') {
      const baseURL = 'https://101972498yahu.vicp.fun';
      user.value.avatarUrl = baseURL + res.data.avatar_url;
      alert(res.data.msg || '头像上传成功');
    } else {
      throw new Error(res.data.msg || `头像上传失败 (code=${res.status})`);
    }
  } catch (e) {
    console.error('头像上传失败', e);
    alert(e.message || '头像上传失败，请检查网络或后端服务');
  }
};

const changeNickname = async () => {
  const newNick = prompt('请输入新的昵称：', user.value.nickname);
  if (newNick && newNick !== user.value.nickname) {
    try {
      await updateNickname(Number(user.value.user_id), newNick);
      user.value.nickname = newNick;
      alert('昵称修改成功');
    } catch (err) {
      console.error('昵称修改失败', err);
      alert('昵称修改失败');
    }
  }
};

const changePassword = () => {
  showPasswordModal.value = true;
};

const submitPasswordChange = async () => {
  const userId = localStorage.getItem('userId');
  const email = user.value.email;

  try {
    const res = await updatePassword(
      userId,
      password.value.old,
      password.value.new,
      email
    );

    if (res.data.status === 'success') {
      alert(res.data.msg || '密码修改成功');
      showPasswordModal.value = false;
    } else {
      alert(res.data.msg || '密码修改失败');
    }
  } catch (err) {
    console.error('密码修改接口调用失败', err);
    alert(err.response?.data?.msg || '网络或服务器错误');
  } finally {
    password.value = { old: '', new: '' };
  }
};

const editSignature = async () => {
  const newSig = prompt('请输入新的个性签名：', user.value.signature);
  if (newSig && newSig !== user.value.signature) {
    try {
      const userId = localStorage.getItem('userId');
      const res = await updateBio(userId, newSig);

      if (res.data.status === 'success') {
        user.value.signature = res.data.personal_message;
        alert(res.data.msg || '个性签名更新成功');
      } else {
        alert(res.data.msg || '签名更新失败');
      }
    } catch (err) {
      console.error('签名更新失败', err);
      alert(err.response?.data?.msg || '网络或服务器错误');
    }
  }
};
</script>

<style scoped>
.profile-container {
  display: flex;
  justify-content: center;
  align-items: center;
  height: 100vh;
  background: linear-gradient(135deg, #667eea, #764ba2);
}

.profile-card {
  background: white;
  padding: 2rem;
  border-radius: 16px;
  box-shadow: 0 10px 30px rgba(0, 0, 0, 0.1);
  width: 340px;
  text-align: center;
}

.avatar {
  width: 100px;
  height: 100px;
  border-radius: 50%;
  object-fit: cover;
  margin-bottom: 1rem;
}

.back-btn {
  position: absolute;
  top: 20px;
  left: 20px;
  background: none;
  border: none;
  color: white;
  font-size: 1rem;
  cursor: pointer;
  font-weight: bold;
}

.back-btn:hover {
  text-decoration: underline;
}

h2 {
  margin: 0.5rem 0;
  color: #333;
}

.username {
  font-size: 0.9rem;
  color: #666;
}

.signature {
  font-style: italic;
  color: #555;
  margin-top: 0.5rem;
  text-align: center; /* 整体居中 */
}

.signature ul {
  list-style: none;
  padding: 0;
  margin: 0;
  display: inline-block; /* 让列表宽度自适应内容 */
  text-align: left; /* 列表内容左对齐 */
  min-width: 200px; /* 设置最小宽度防止内容过短导致过于靠左 */
}

.signature li {
  margin: 0;
}

.signature button {
  background: #667eea; /* 与其他按钮保持相同的主色调 */
  color: white;
  border: none;
  padding: 0.4rem 0.8rem; /* 添加内边距使按钮更饱满 */
  border-radius: 8px; /* 与其他按钮保持相同的圆角 */
  cursor: pointer;
  margin-left: 8px;
  font-size: 0.9rem; /* 与其他按钮保持相同的字体大小 */
  transition: background 0.2s; /* 添加过渡效果 */
}

.signature button:hover {
  background: #5b6cd8; /* 与其他按钮保持相同的悬停效果 */
  text-decoration: none; /* 移除悬停时的下划线 */
}

.info-list {
  list-style: none;
  padding: 0;
  margin: 1rem 0;
  text-align: left;
}

.info-list li {
  margin-bottom: 0.5rem;
  color: #444;
}

.actions {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
  margin-top: 1rem;
}

.actions button {
  background: #667eea;
  color: white;
  border: none;
  padding: 0.5rem;
  border-radius: 8px;
  cursor: pointer;
  font-size: 0.9rem;
}

.actions button:hover {
  background: #5b6cd8;
}

.logout-btn {
  background: #e53e3e;
  color: white;
  border: none;
  padding: 0.6rem 1rem;
  border-radius: 8px;
  cursor: pointer;
  font-weight: bold;
  margin-top: 1rem;
}

.logout-btn:hover {
  background: #c53030;
}

.modal {
  position: fixed;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background: rgba(0, 0, 0, 0.4);
  display: flex;
  justify-content: center;
  align-items: center;
}

.modal-content {
  background: white;
  padding: 1.5rem;
  border-radius: 12px;
  width: 300px;
  text-align: center;
}

.modal-content input {
  width: 100%;
  padding: 0.5rem;
  margin-top: 0.5rem;
  border: 1px solid #ccc;
  border-radius: 8px;
}

.modal-buttons {
  display: flex;
  justify-content: space-between;
  margin-top: 1rem;
}

.modal-buttons button {
  padding: 0.5rem 1rem;
  border: none;
  background: #667eea;
  color: white;
  border-radius: 8px;
  cursor: pointer;
}

.modal-buttons button:hover {
  background: #5b6cd8;
}
</style>