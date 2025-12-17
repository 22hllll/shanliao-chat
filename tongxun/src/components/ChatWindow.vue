<template> 
  <div class="chat-window">
    <!-- 手机端侧边栏切换按钮 -->
    <button class="mobile-sidebar-toggle" @click="sidebarOpen = !sidebarOpen">☰</button>

    <!-- 侧边栏 -->
    <div class="sidebar" :class="{ open: sidebarOpen }">
      <div class="nav-buttons">
        <button :class="{ active: activeTab === 'friends' }" @click="switchTab('friends')">好友</button>
        <button :class="{ active: activeTab === 'groups' }" @click="switchTab('groups')">群聊</button>
      </div>

      <!-- 好友操作 -->
      <div v-if="activeTab === 'friends'" class="sidebar-actions-top">
        <button class="primary-btn" @click="showAddDialog = true">添加好友</button>
        <button class="secondary-btn" @click="goRequests">查看好友申请</button>
        <button class="secondary-btn" @click="goBlocked">查看已拉黑列表</button>
      </div>

      <!-- 好友列表 -->
      <ul v-if="activeTab === 'friends'" class="list">
        <li
          v-for="f in friends"
          :key="f.id"
          :class="{ selected: selectedFriend?.id === f.id, blacklisted: f.blacklisted }"
          @click="selectFriend(f)"
        >
          <img :src="f.avatar ? `${baseURL}${f.avatar}` : defaultAvatar" class="small-avatar" />
          <div class="name-box">{{ f.nickname || f.username }}</div>
          <span class="status-dot" :class="{ online: f.is_online, blacklisted: f.blacklisted }"></span>
          <span v-if="unreadFriend[f.id]" class="unread-dot"></span>
        </li>
      </ul>

      <!-- 群聊列表 -->
      <ul v-if="activeTab === 'groups'" class="list">
        <li
          v-for="g in groups"
          :key="g.id"
          :class="{ selected: selectedGroup?.id === g.id }"
          @click="selectGroup(g)"
        >
          <div class="name-box">{{ g.name }}</div>
          <span v-if="unreadGroup[g.id]" class="unread-dot"></span>
        </li>
      </ul>

      <!-- 操作按钮 -->
      <FriendActions
        v-if="activeTab === 'friends' && selectedFriend"
        :current="selectedFriend"
        @add="showAddDialog = true"
        @remove="confirmDelete(selectedFriend)"
        @toggle-block="selectedFriend.blacklisted ? unblock(selectedFriend) : blacklist(selectedFriend)"
      />

      <div v-if="activeTab === 'groups' && selectedGroup" class="actions">
        <button @click="leaveGroup(selectedGroup)">退出群聊</button>
        <button @click="deleteGroup(selectedGroup)">删除群聊</button>
      </div>
    </div>

    <!-- 聊天区 -->
    <div class="chat-area">
      <div class="chat-header">
        <h3 v-if="selectedFriend" @click="goToProfile(selectedFriend.id)" class="clickable-name">
          {{ currentChatName }}
        </h3>
        <h3 v-else>{{ currentChatName }}</h3>
      </div>

      <div class="messages">
        <div v-for="m in messages" :key="m.id" :class="['message', m.isMine ? 'mine' : 'their']">
          <div class="bubble">
            <template v-if="isFileMessage(m.content)">
              <template v-if="isImageFile(m.content)">
                <img :src="m.content" alt="图片" class="chat-image" />
              </template>
              <template v-else>
                <span class="file-link" @click="forceDownload(m.content)">
                  📄 {{ extractFileName(m.content) }}
                </span>
              </template>
            </template>

            <template v-else>{{ m.content }}</template>
          </div>
          <div v-if="m.isRead" class="read-label">✔已读</div>
        </div>
      </div>

      <div class="chat-input">
        <input v-model="newMsg" @keyup.enter="sendMessage" placeholder="请输入消息..." />
        <button @click="sendMessage">发送</button>

        <label class="icon-btn" title="上传文件">
          📎
          <input type="file" @change="handleFileChange" style="display: none;" />
        </label>
      </div>
    </div>

    <AddFriendDialog :visible="showAddDialog" @close="showAddDialog = false" />
    <audio id="notify-sound" src="/notify.mp3" preload="auto"></audio>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted, onBeforeUnmount, watch } from 'vue';
import { useRouter } from 'vue-router';
import AddFriendDialog from '@/components/AddFriendDialog.vue';
import FriendActions from '@/components/FriendActions.vue';
import {
  getFriends,
  blockFriendRequest,
  unblockFriend,
  deleteFriend as apiDeleteFriend
} from '@/services/user';
import { fetchPrivateChatHistory } from '@/services/chat';
import { markMessagesAsRead, uploadChatFile } from '@/services/chat';
import { useOnlineStatus } from '@/composables/useOnlineStatus';

const sidebarOpen = ref(false);
// ========== 状态 ==========
const showVideoCall = ref(false);
const currentUserId = Number(localStorage.getItem('userId'));
const selectedUserId = computed(() => selectedFriend.value?.id || null);

const incomingCall = reactive({
  visible: false,
  caller: null,
  fromId: null,
});

const router = useRouter();
const baseURL = import.meta.env.VITE_API_BASE;
const defaultAvatar = '/default-avatar.png';

const activeTab = ref('friends');
const showAddDialog = ref(false);
const loading = ref(false);
const friends = reactive([]);
const groups = reactive([{ id: 3, name: '前端组' }, { id: 4, name: '后端组' }]);
const selectedFriend = ref(null);
const selectedGroup = ref(null);
const messages = ref([]);
const newMsg = ref('');
const unreadFriend = reactive({});
const unreadGroup = reactive({});
const messageMap = reactive({});

// 使用全局在线状态管理
const { initOnlineWS, addStatusListener, getUserOnlineStatus, updateFriends } = useOnlineStatus();

// WebSocket 实例 (移除 wsOnline，使用全局管理)
let wsPrivate = null;
let wsGroup = null;

// 设置全局在线状态监听器
function setupOnlineStatusListener() {
  const cleanup = addStatusListener((type, data) => {
    if (type === 'batch_update') {
      // 批量更新在线状态
      friends.forEach(f => f.is_online = false);
      data.forEach(user => {
        const friend = friends.find(f => f.id === user.user_id);
        if (friend) friend.is_online = user.online;
      });
    } else if (type === 'single_update') {
      // 单个用户状态更新
      const friend = friends.find(f => f.id === data.user_id);
      if (friend) friend.is_online = data.online;
    } else if (type === 'friend_request') {
      // 好友请求
      if (confirm(`收到 ${data.nickname} 的好友申请，是否查看？`)) {
        router.push({ name: 'FriendRequests' });
      }
    }
  });
  
  // 返回清理函数
  return cleanup;
}

function connectPrivateWS(to) {
  if (wsPrivate) wsPrivate.close();

  const myId = localStorage.getItem('userId');
  wsPrivate = new WebSocket(`${import.meta.env.VITE_WS_PRIVATE_URL}${myId}/`);

wsPrivate.onmessage = e => {
  const msg = JSON.parse(e.data);
  const myId = Number(localStorage.getItem('userId'));

  if (msg.type === 'private_message') {
    const fromId = msg.from_user_id;
    const toId = msg.to_user_id;
    const isMine = fromId === myId;
    const otherId = isMine ? toId : fromId;

    if (!messageMap[otherId]) messageMap[otherId] = [];

    const data = {
      id: msg.id || Date.now(),
      content: msg.content,
      isMine,
      isRead: isMine ? true : msg.is_read || false,
      timestamp: msg.timestamp || Date.now()
    };

    messageMap[otherId].push(data);

    if (selectedFriend.value?.id === otherId) {
      messages.value = messageMap[otherId];
      autoMarkMessagesAsRead();
    } else {
      unreadFriend[otherId] = true;
      const sender = friends.find(f => f.id === fromId);
      notify('新消息', `来自 ${sender?.nickname || '某人'} 的新消息`);
    }
  }

  if (msg.type === 'message_read_ack') {
    const { message_ids, from_user_id } = msg;

    // 更新 messageMap（所有好友的消息记录）
    if (messageMap[from_user_id]) {
      messageMap[from_user_id].forEach(m => {
        if (message_ids.includes(m.id)) {
          m.isRead = true;
        }
      });
    }

    // 如果当前正在和这个人聊天，刷新 UI
    if (selectedFriend.value?.id === from_user_id) {
      messages.value = [...messageMap[from_user_id]];
    }

    console.log("收到对方已读回执：", message_ids);
  }
};

  function notify(title, body) {
  // 桌面通知
  if (Notification.permission === 'granted') {
    new Notification(title, { body });
  } else if (Notification.permission !== 'denied') {
    Notification.requestPermission().then(permission => {
      if (permission === 'granted') {
        new Notification(title, { body });
      }
    });
  }
  // 播放提示音
  const audio = document.getElementById("notify-sound");
  if (audio) {
    audio.currentTime = 0;
    audio.play().catch(() => console.warn('播放提示音失败'));
  }
  // 手机震动
  navigator.vibrate?.([200,100,200]);
  }



  wsPrivate.onopen = () => {
    console.log('私聊WS open');
  };

  wsPrivate.onerror = () => {
    console.error('私聊WS error');
  };
}

function goToProfile(userId) {
  if (userId) {
    router.push({ name: 'Profile', query: { id: String(userId) } });
  }
}


function connectGroupWS(to) {
  if (wsGroup) wsGroup.close();
  wsGroup = new WebSocket(`${import.meta.env.VITE_WS_GROUP_URL}${to.id}/`);
  wsGroup.onmessage = e => {
    const msg = JSON.parse(e.data);
    if (msg.type === 'group_message') {
      const data = { id: +new Date(), content: msg.content, isMine: false };
      if (selectedGroup.value?.id === msg.group_id) {
        messages.value.push(data);
      } else {
        unreadGroup[msg.group_id] = true;
      }
    }
  };
  wsGroup.onopen = () => console.log('群聊WS open'), wsGroup.onerror = () => console.error('群聊WS error');
}

async function autoMarkMessagesAsRead() {
  const userId = Number(localStorage.getItem('userId'));
  if (!selectedFriend.value || !messages.value.length) return;

  const unreadMsgIds = messages.value
    .filter(m => !m.isMine && !m.isRead)
    .map(m => m.id);

  if (unreadMsgIds.length === 0) return;

  try {
    const res = await markMessagesAsRead(userId, selectedFriend.value.id, unreadMsgIds);
    console.log(`标记了 ${res.updated_count} 条消息为已读`);

    messages.value.forEach(m => {
      if (unreadMsgIds.includes(m.id)) m.isRead = true;
    });

    if (wsPrivate && wsPrivate.readyState === WebSocket.OPEN) {
      wsPrivate.send(JSON.stringify({
        type: 'message_read_ack',
        message_ids: unreadMsgIds,
        from_user_id: userId,
        to_user_id: selectedFriend.value.id
      }));
    }
  } catch (e) {
    console.error('标记消息已读失败', e);
  }
}



async function loadChatHistory(friendId) {
  try {
    const { messages: history } = await fetchPrivateChatHistory(friendId);
    messageMap[friendId] = history;
    if (selectedFriend.value?.id === friendId) {
      messages.value = history;
    }
  } catch (err) {
    console.error('获取聊天记录失败', err);
  }
}

// 修改：获取好友列表时初始化拉黑状态
async function fetchFriends() {
  try {
    const res = await getFriends({ id: localStorage.getItem('userId') });
    if (res.data.status === 'success') {
      friends.length = 0; // 清空列表避免重复
      res.data.friends.forEach(f => {
        // 标记是否在拉黑列表中
        f.blacklisted = res.data.blocked?.some(b => b.id === f.id) || false;
        // 从全局状态获取在线状态
        f.is_online = getUserOnlineStatus(f.id);
        friends.push(f);
      });
      
      // 更新全局好友列表
      updateFriends(friends);
    } else {
      alert('获取好友失败');
    }
  } catch {
    alert('获取好友失败');
  }
}

onMounted(() => {
  // 确保在线状态连接已初始化（如果 App.vue 中未初始化）
  const userId = localStorage.getItem('userId');
  if (userId) {
    initOnlineWS();
  }
  
  // 设置在线状态监听器
  const cleanupListener = setupOnlineStatusListener();
  
  // 获取好友列表
  fetchFriends();
  
  // 组件卸载时清理监听器
  onBeforeUnmount(() => {
    cleanupListener();
  });
});

onBeforeUnmount(() => {
  // 不关闭全局在线状态连接，让其他页面继续使用
  wsPrivate?.close();
  wsGroup?.close();
});

// 修改：选中好友时处理拉黑状态
watch(selectedFriend, async (to) => {
  if (to) {
    unreadFriend[to.id] = false;

    // 拉黑好友清空聊天记录
    if (to.blacklisted) {
      messages.value = [];
      return;
    }

    if (!messageMap[to.id]) {
      await loadChatHistory(to.id);
    } else {
      messages.value = messageMap[to.id];
    }

    connectPrivateWS(to);
    autoMarkMessagesAsRead();
  } else {
    messages.value = [];
  }
});

watch(selectedGroup, (g) => {
  messages.value = [];
  if (g) {
    unreadGroup[g.id] = false;
    connectGroupWS(g);
  }
});

function switchTab(tab) {
  activeTab.value = tab;
  selectedFriend.value = null;
  selectedGroup.value = null;
}

function selectFriend(f) {
  selectedFriend.value = f;
}

function selectGroup(g) {
  selectedGroup.value = g;
}

// 修改：发送消息时检查拉黑状态
function sendMessage() {
  const content = newMsg.value.trim();
  if (!content) return;

  const targetId = selectedFriend.value?.id;

  // 检查是否被拉黑
  if (targetId) {
    const isBlacklisted = selectedFriend.value.blacklisted || friends.find(f => f.id === targetId)?.blacklisted;
    if (isBlacklisted) {
      alert('无法发送消息，因为您与该好友已拉黑');
      return;
    }
  }

  const msg = {
    type: selectedFriend.value ? 'private_message' : 'group_message',
    message_type: 'text',
    content
  };

  if (selectedFriend.value) {
  const toId = selectedFriend.value.id;
  msg.to_user_id = toId;

  const myMsg = { id: +new Date(), content, isMine: true };

  if (!messageMap[toId]) messageMap[toId] = [];
  messageMap[toId].push(myMsg);

  messages.value = messageMap[toId];
  wsPrivate?.send(JSON.stringify(msg));
  } else if (selectedGroup.value) {
    msg.group_id = selectedGroup.value.id;
    messages.value.push({ id: +new Date(), content, isMine: true });
    wsGroup?.send(JSON.stringify(msg));
  }

  newMsg.value = '';
}

async function handleFileChange(event) {
  const file = event.target.files[0];
  if (!file) return;

  try {
    const fileUrl = await uploadChatFile(file);

    const msg = {
      type: selectedFriend.value ? 'private_message' : 'group_message',
      message_type: 'file',
      content: fileUrl,
      ...(selectedFriend.value
        ? { to_user_id: selectedFriend.value.id }
        : { group_id: selectedGroup.value.id })
    };

    // 检查拉黑状态（文件消息同样限制）
    if (selectedFriend.value?.blacklisted) {
      alert('无法发送文件，因为您与该好友已拉黑');
      return;
    }

    messages.value.push({
      id: +new Date(),
      content: fileUrl,
      isMine: true
    });

    if (selectedFriend.value) {
      wsPrivate?.send(JSON.stringify(msg));
    } else {
      wsGroup?.send(JSON.stringify(msg));
    }

  } catch (err) {
    alert('上传失败，请重试');
  } finally {
    event.target.value = '';
  }
}

function confirmDelete(f) {
  if (!confirm(`删除好友 ${f.nickname || f.username}?`)) return;
  doDelete(f);
}
async function doDelete(f) {
  loading.value = true;
  try {
    const res = await apiDeleteFriend(localStorage.getItem('userId'), f.id);
    if (res.data.status === 'success') {
      friends.splice(friends.indexOf(f), 1);
      selectedFriend.value = null;
      alert('删除成功');
    } else alert(res.data.message || '删除失败');
  } catch {
    alert('网络异常');
  } finally { loading.value = false; }
}

// 修改：拉黑操作（清空聊天记录）
async function blacklist(f) {
  loading.value = true;
  const fromId = localStorage.getItem('userId');
  const res = await blockFriendRequest(fromId, f.id);
  loading.value = false;

  if (res.data.status === 'success') {
    f.blacklisted = true;
    alert('已拉黑');
    // 清空当前聊天记录
    if (selectedFriend.value?.id === f.id) {
      messages.value = [];
      messageMap[f.id] = [];
    }
  } else {
    alert(res.data.message || '拉黑失败');
  }
}

// 修改：取消拉黑操作
async function unblock(f) {
  loading.value = true;
  const fromId = localStorage.getItem('userId');
  const res = await unblockFriend(fromId, f.id);
  loading.value = false;
  if (res.data.status === 'success') {
    f.blacklisted = false;
    alert('已取消拉黑');
  } else {
    alert(res.data.message || '取消失败');
  }
}

async function forceDownload(url) {
  try {
    const fileName = decodeURIComponent(url.split('/').pop());

    const head = await fetch(url, { method: 'HEAD' });
    const contentLength = head.headers.get('Content-Length');

    if (contentLength && parseInt(contentLength) > 5 * 1024 * 1024) {
      const a = document.createElement('a');
      a.href = url;
      a.download = fileName;
      a.target = '_blank';
      a.click();
    } else {
      const response = await fetch(url);
      const blob = await response.blob();
      const link = document.createElement('a');
      link.href = URL.createObjectURL(blob);
      link.download = fileName;
      link.click();
      URL.revokeObjectURL(link.href);
    }
  } catch (err) {
    alert('下载失败');
    console.error(err);
  }
}

function goRequests() { router.push({ name: 'FriendRequests' }); }
function goBlocked() { router.push({ name: 'BlockedList' }); }

const currentChatName = computed(() => selectedFriend.value?.nickname || selectedGroup.value?.name || '请选择对话');

function isFileMessage(content) {
  return content.startsWith('http') && content.includes('/download_files/');
}

function isImageFile(content) {
  const imageExtensions = ['.png', '.jpg', '.jpeg', '.gif', '.bmp', '.webp'];
  return imageExtensions.some(ext => content.toLowerCase().endsWith(ext));
}

function extractFileName(url) { try {return decodeURIComponent(url.split('/').pop())} catch {return '文件'} }
</script>

<style scoped>
/* 聊天窗口主容器 */
.chat-window {
  display: flex;
  height: 100vh;
  overflow: hidden;
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
  background: var(--bg-gradient);
  position: relative;
}

/* 手机端侧边栏切换按钮 */
.mobile-sidebar-toggle {
  display: none;
  position: fixed;
  top: var(--space-4);
  left: var(--space-4);
  z-index: 1000;
  background: var(--primary-gradient);
  color: var(--text-white);
  border: none;
  border-radius: var(--radius-lg);
  padding: var(--space-3);
  font-size: 1.2rem;
  cursor: pointer;
  box-shadow: var(--shadow-lg);
  transition: all var(--transition-normal);
}

.mobile-sidebar-toggle:hover {
  transform: scale(1.05);
  box-shadow: var(--shadow-xl);
}

/* 侧边栏 */
.sidebar {
  width: 320px;
  background: rgba(255, 255, 255, 0.95);
  backdrop-filter: blur(20px);
  border-right: 1px solid rgba(255, 255, 255, 0.2);
  padding: var(--space-6);
  box-sizing: border-box;
  display: flex;
  flex-direction: column;
  transition: transform var(--transition-normal);
  flex-shrink: 0;
  box-shadow: var(--shadow-lg);
}

/* 导航按钮 */
.nav-buttons {
  display: flex;
  gap: var(--space-2);
  margin-bottom: var(--space-6);
  background: var(--bg-secondary);
  padding: var(--space-1);
  border-radius: var(--radius-full);
  position: relative;
}

.nav-buttons button {
  flex: 1;
  padding: var(--space-3) var(--space-4);
  border-radius: var(--radius-full);
  border: none;
  background: transparent;
  font-weight: 600;
  cursor: pointer;
  transition: all var(--transition-normal);
  position: relative;
  z-index: 2;
  color: var(--text-secondary);
}

.nav-buttons button.active {
  color: var(--text-white);
  background: var(--primary-gradient);
  box-shadow: var(--shadow-md);
}

.nav-buttons button:hover:not(.active) {
  background: rgba(102, 126, 234, 0.1);
  color: var(--primary-color);
}

/* 操作按钮区 */
.sidebar-actions-top {
  display: flex;
  flex-direction: column;
  gap: var(--space-3);
  margin-bottom: var(--space-4);
}

.primary-btn {
  background: var(--primary-gradient);
  color: var(--text-white);
  border: none;
  padding: var(--space-3) var(--space-4);
  border-radius: var(--radius-lg);
  cursor: pointer;
  font-weight: 600;
  transition: all var(--transition-normal);
  display: flex;
  align-items: center;
  justify-content: center;
  gap: var(--space-2);
}

.primary-btn:hover {
  transform: translateY(-2px);
  box-shadow: var(--shadow-lg);
}

.primary-btn:before {
  content: '➕';
  font-size: 0.9rem;
}

.secondary-btn {
  background: var(--bg-primary);
  color: var(--primary-color);
  border: 2px solid var(--primary-color);
  padding: var(--space-3) var(--space-4);
  border-radius: var(--radius-lg);
  cursor: pointer;
  font-weight: 600;
  transition: all var(--transition-normal);
  display: flex;
  align-items: center;
  justify-content: center;
  gap: var(--space-2);
}

.secondary-btn:hover {
  background: var(--primary-color);
  color: var(--text-white);
  transform: translateY(-1px);
}

/* 好友/群列表 */
.list {
  flex: 1;
  overflow-y: auto;
  list-style: none;
  padding: 0;
  margin: 0 0 var(--space-4);
  scrollbar-width: thin;
}

.list li {
  display: flex;
  align-items: center;
  padding: var(--space-3);
  margin-bottom: var(--space-2);
  border-radius: var(--radius-lg);
  cursor: pointer;
  transition: all var(--transition-normal);
  position: relative;
  background: var(--bg-primary);
  border: 1px solid transparent;
}

.list li:hover {
  background: linear-gradient(135deg, #f8fafc, #e2e8f0);
  transform: translateX(4px);
  box-shadow: var(--shadow-md);
}

.list li.selected {
  background: linear-gradient(135deg, #e0e7ff, #c7d2fe);
  border-color: var(--primary-color);
  font-weight: 700;
  color: var(--primary-dark);
  box-shadow: var(--shadow-md);
}

.list li.blacklisted {
  opacity: 0.6;
  background: linear-gradient(135deg, #fef2f2, #fee2e2);
}

.list li.blacklisted .name-box {
  text-decoration: line-through;
}

.small-avatar {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  object-fit: cover;
  margin-right: var(--space-3);
  border: 2px solid var(--bg-secondary);
  transition: all var(--transition-normal);
}

.list li:hover .small-avatar {
  border-color: var(--primary-color);
}

.name-box {
  background: rgba(102, 126, 234, 0.1);
  padding: var(--space-2) var(--space-3);
  border-radius: var(--radius-full);
  text-align: center;
  flex: 1;
  font-weight: 500;
  transition: all var(--transition-normal);
}

.list li.selected .name-box {
  background: rgba(67, 56, 202, 0.2);
  color: var(--primary-dark);
}

/* 状态点 */
.status-dot {
  width: 12px;
  height: 12px;
  border-radius: 50%;
  background: var(--text-light);
  margin-left: var(--space-2);
  position: relative;
  border: 2px solid var(--bg-primary);
  transition: all var(--transition-normal);
}

.status-dot.online {
  background: var(--success-color);
  box-shadow: 0 0 0 2px rgba(16, 185, 129, 0.3);
  animation: pulse 2s infinite;
}

.status-dot.blacklisted {
  background: var(--error-color);
}

.unread-dot {
  width: 8px;
  height: 8px;
  background: var(--error-color);
  border-radius: 50%;
  margin-left: var(--space-2);
  animation: pulse 1.5s infinite;
}

/* 操作按钮 */
.actions {
  border-top: 1px solid var(--bg-tertiary);
  padding-top: var(--space-4);
  display: flex;
  gap: var(--space-2);
  justify-content: center;
  flex-wrap: wrap;
}

.actions button {
  padding: var(--space-2) var(--space-4);
  border-radius: var(--radius-lg);
  border: none;
  background: var(--primary-gradient);
  color: var(--text-white);
  cursor: pointer;
  font-weight: 500;
  transition: all var(--transition-normal);
}

.actions button:hover {
  transform: translateY(-2px);
  box-shadow: var(--shadow-md);
}

/* 聊天区域 */
.chat-area {
  flex: 1;
  display: flex;
  flex-direction: column;
  background: linear-gradient(135deg, #f8fafc 0%, #e2e8f0 100%);
  position: relative;
  min-width: 0;
  backdrop-filter: blur(10px);
}

.chat-header {
  background: var(--primary-gradient);
  color: var(--text-white);
  padding: var(--space-4) var(--space-6);
  font-weight: 600;
  box-shadow: var(--shadow-lg);
  position: relative;
  z-index: 10;
}

.chat-header h3 {
  margin: 0;
  font-size: 1.2rem;
  display: flex;
  align-items: center;
  gap: var(--space-2);
}

.clickable-name {
  cursor: pointer;
  transition: all var(--transition-fast);
  border-radius: var(--radius-md);
  padding: var(--space-1) var(--space-2);
}

.clickable-name:hover {
  background: rgba(255, 255, 255, 0.1);
  transform: scale(1.02);
}

/* 消息列表 */
.messages {
  flex: 1 1 auto;
  overflow-y: auto;
  padding: var(--space-6);
  min-height: 0;
  background: transparent;
  position: relative;
}

.messages:before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: url('data:image/svg+xml,<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><defs><pattern id="grain" width="100" height="100" patternUnits="userSpaceOnUse"><circle cx="25" cy="25" r="1" fill="%23667eea" opacity="0.03"/><circle cx="75" cy="75" r="1" fill="%23764ba2" opacity="0.03"/></pattern></defs><rect width="100" height="100" fill="url(%23grain)"/></svg>') repeat;
  pointer-events: none;
  z-index: 0;
}

.message {
  max-width: 70%;
  margin: var(--space-3) 0;
  position: relative;
  z-index: 1;
  animation: fadeIn var(--transition-normal) ease-out;
  width: auto;
  display: flex;
  flex-direction: column;
}

.bubble {
  padding: var(--space-3) var(--space-4);
  border-radius: var(--radius-lg);
  position: relative;
  word-wrap: break-word;
  box-shadow: var(--shadow-sm);
  transition: all var(--transition-normal);
  display: inline-block;
  width: auto;
  min-width: 0;
}

.message.their {
  align-self: flex-start;
}

.message.their .bubble {
  background: linear-gradient(135deg, #ffffff, #f8fafc);
  color: var(--text-primary);
  border-bottom-left-radius: var(--radius-sm);
  border: 1px solid var(--bg-tertiary);
}

.message.mine {
  align-self: flex-end;
  margin-left: auto;
}

.message.mine .bubble {
  background: var(--primary-gradient);
  color: var(--text-white);
  border-bottom-right-radius: var(--radius-sm);
}

.message:hover .bubble {
  transform: scale(1.02);
  box-shadow: var(--shadow-md);
}

.read-label {
  font-size: 0.75rem;
  color: var(--success-color);
  margin-left: var(--space-2);
  user-select: none;
  display: inline-block;
  margin-top: var(--space-1);
  font-weight: 500;
}

/* 文件消息 */
.file-link {
  color: var(--info-color);
  cursor: pointer;
  font-weight: 600;
  text-decoration: underline;
  transition: color var(--transition-fast);
}

.file-link:hover {
  color: var(--primary-dark);
}

.chat-image {
  max-width: 250px;
  max-height: 200px;
  border-radius: var(--radius-lg);
  cursor: pointer;
  margin: var(--space-2) 0;
  transition: all var(--transition-normal);
  box-shadow: var(--shadow-md);
}

.chat-image:hover {
  transform: scale(1.05);
  box-shadow: var(--shadow-lg);
}

/* 聊天输入 */
.chat-input {
  flex-shrink: 0;
  display: flex;
  align-items: center;
  gap: var(--space-3);
  padding: var(--space-4) var(--space-6);
  background: rgba(255, 255, 255, 0.95);
  backdrop-filter: blur(20px);
  border-top: 1px solid rgba(255, 255, 255, 0.2);
  z-index: 10;
  box-shadow: var(--shadow-lg);
}

.chat-input input {
  flex: 1;
  padding: var(--space-3) var(--space-4);
  border-radius: var(--radius-full);
  border: 2px solid var(--bg-tertiary);
  background: var(--bg-primary);
  font-size: 1rem;
  transition: all var(--transition-normal);
  outline: none;
}

.chat-input input:focus {
  border-color: var(--primary-color);
  box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
  transform: scale(1.02);
}

.chat-input button {
  padding: var(--space-3) var(--space-6);
  border-radius: var(--radius-full);
  border: none;
  background: var(--primary-gradient);
  color: var(--text-white);
  cursor: pointer;
  font-weight: 600;
  transition: all var(--transition-normal);
  display: flex;
  align-items: center;
  gap: var(--space-2);
}

.chat-input button:hover {
  transform: translateY(-2px) scale(1.05);
  box-shadow: var(--shadow-lg);
}

.chat-input button:before {
  content: '🚀';
  font-size: 1rem;
}

.icon-btn {
  background: var(--secondary-gradient);
  color: var(--text-white);
  padding: var(--space-3);
  border-radius: 50%;
  cursor: pointer;
  transition: all var(--transition-normal);
  display: flex;
  align-items: center;
  justify-content: center;
  width: 48px;
  height: 48px;
}

.icon-btn:hover {
  transform: scale(1.1) rotate(10deg);
  box-shadow: var(--shadow-md);
}

/* 响应式设计 */
@media (max-width: 768px) {
  .chat-window {
    flex-direction: column;
  }
  
  .sidebar {
    position: fixed;
    top: 0;
    left: 0;
    height: 100vh;
    z-index: 999;
    transform: translateX(-100%);
    box-shadow: var(--shadow-xl);
    width: 300px;
  }
  
  .sidebar.open {
    transform: translateX(0);
  }
  
  .chat-area {
    flex: 1;
    width: 100%;
    min-height: 0;
  }
  
  .mobile-sidebar-toggle {
    display: block;
  }
  
  .messages {
    padding: var(--space-4);
  }
  
  .chat-input {
    padding: var(--space-3) var(--space-4);
    gap: var(--space-2);
  }
  
  .message {
    max-width: 85%;
  }
}

@media (max-width: 480px) {
  .sidebar {
    width: 280px;
    padding: var(--space-4);
  }
  
  .mobile-sidebar-toggle {
    top: var(--space-2);
    left: var(--space-2);
    padding: var(--space-2);
  }
  
  .chat-header {
    padding: var(--space-3) var(--space-4);
  }
  
  .chat-input input {
    font-size: 0.9rem;
  }
  
  .message {
    max-width: 90%;
  }
  
  .bubble {
    padding: var(--space-2) var(--space-3);
  }
}

/* 动画关键帧 */
@keyframes fadeIn {
  from {
    opacity: 0;
    transform: translateY(10px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

@keyframes pulse {
  0%, 100% {
    transform: scale(1);
  }
  50% {
    transform: scale(1.1);
  }
}
</style>
