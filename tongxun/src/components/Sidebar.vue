<template>
  <div class="modern-sidebar">
    <!-- 头部Logo区域 -->
    <div class="sidebar-header">
      <div class="logo-container">
        <div class="logo-icon">💬</div>
        <h2 class="app-name">汕聊</h2>
      </div>
    </div>

    <!-- 模式切换器 -->
    <div class="nav-switcher">
      <button 
        :class="{ active: mode === 'friend' }" 
        @click="switchMode('friend')"
        class="nav-btn"
      >
        <span class="nav-icon">👥</span>
        <span class="nav-text">好友</span>
        <div class="active-indicator"></div>
      </button>
      <button 
        :class="{ active: mode === 'group' }" 
        @click="switchMode('group')"
        class="nav-btn"
      >
        <span class="nav-icon">👥</span>
        <span class="nav-text">群聊</span>
        <div class="active-indicator"></div>
      </button>
    </div>

    <!-- 操作按钮区 -->
    <div class="action-section">
      <FriendActions 
        :mode="mode" 
        :current="selected" 
        @refresh="load" 
        class="friend-actions-component"
      />
    </div>

    <!-- 列表区域 -->
    <div class="list-container">
      <div class="list-header">
        <h3 class="list-title">
          {{ mode === 'friend' ? '好友列表' : '群聊列表' }}
        </h3>
        <span class="list-count">{{ filteredList.length }}</span>
      </div>
      
      <div class="list-content">
        <transition-group name="list-item" tag="ul" class="contact-list">
          <li 
            v-for="item in filteredList" 
            :key="item.id"
            @click="selectItem(item)"
            :class="{ selected: selected?.id === item.id }"
            class="contact-item"
          >
            <div class="item-avatar">
              <div class="avatar-circle">
                <span class="avatar-emoji">
                  {{ mode === 'friend' ? '👤' : '👥' }}
                </span>
              </div>
              <div v-if="item.unreadCount" class="unread-badge">{{ item.unreadCount }}</div>
            </div>
            
            <div class="item-content">
              <div class="item-name">{{ item.name }}</div>
              <div class="item-status">
                <span v-if="mode === 'friend' && item.blocked" class="status-blocked">已拉黑</span>
                <span v-else-if="mode === 'friend'" class="status-online">在线</span>
                <span v-else class="status-members">{{ item.memberCount || 0 }} 人</span>
              </div>
            </div>
            
            <div class="item-meta">
              <div v-if="item.lastMessage" class="last-message">
                {{ item.lastMessage.substring(0, 20) }}...
              </div>
              <div class="last-time">
                {{ formatTime(item.lastTime) }}
              </div>
            </div>
          </li>
        </transition-group>
        
        <!-- 空状态 -->
        <div v-if="filteredList.length === 0" class="empty-state">
          <div class="empty-icon">
            {{ mode === 'friend' ? '👤' : '👥' }}
          </div>
          <p class="empty-text">
            {{ mode === 'friend' ? '暂无好友' : '暂无群聊' }}
          </p>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue';
import FriendActions from './FriendActions.vue';

const emit = defineEmits(['selectChat']);

const mode = ref('friend');
const selected = ref(null);

// 模拟数据 - 添加更多属性使界面更生动
const friends = ref([
  { 
    id: 1, 
    name: '张三', 
    blocked: false, 
    messages: ['你好'], 
    unreadCount: 2,
    lastMessage: '你好，最近怎么样？',
    lastTime: new Date(Date.now() - 5 * 60 * 1000) // 5分钟前
  },
  { 
    id: 2, 
    name: '李四', 
    blocked: false, 
    messages: [],
    unreadCount: 0,
    lastMessage: '好的，等会联系',
    lastTime: new Date(Date.now() - 2 * 60 * 60 * 1000) // 2小时前
  },
  { 
    id: 3, 
    name: '王五', 
    blocked: true, 
    messages: [],
    unreadCount: 0,
    lastMessage: '',
    lastTime: new Date(Date.now() - 24 * 60 * 60 * 1000) // 1天前
  }
]);

const groups = ref([
  { 
    id: 'g1', 
    name: '开发组', 
    messages: ['欢迎加入'],
    memberCount: 12,
    unreadCount: 1,
    lastMessage: '今天的任务安排',
    lastTime: new Date(Date.now() - 30 * 60 * 1000) // 30分钟前
  },
  { 
    id: 'g2', 
    name: '设计组', 
    messages: [],
    memberCount: 8,
    unreadCount: 0,
    lastMessage: 'UI设计已经完成',
    lastTime: new Date(Date.now() - 4 * 60 * 60 * 1000) // 4小时前
  }
]);

const filteredList = computed(() => {
  return mode.value === 'friend' ? friends.value : groups.value;
});

function switchMode(newMode) {
  mode.value = newMode;
  selected.value = null;
}

function selectItem(item) {
  selected.value = item;
  emit('selectChat', item);
}

function load() {
  // 刷新数据的逻辑
  console.log('刷新数据');
}

// 时间格式化函数
function formatTime(date) {
  if (!date) return '';
  
  const now = new Date();
  const diff = now - date;
  
  if (diff < 60 * 1000) {
    return '刚刚';
  } else if (diff < 60 * 60 * 1000) {
    return `${Math.floor(diff / (60 * 1000))}分钟前`;
  } else if (diff < 24 * 60 * 60 * 1000) {
    return `${Math.floor(diff / (60 * 60 * 1000))}小时前`;
  } else {
    return `${Math.floor(diff / (24 * 60 * 60 * 1000))}天前`;
  }
}
</script>

<style scoped>
/* 现代化侧边栏样式 */
.modern-sidebar {
  width: 320px;
  height: 100vh;
  background: rgba(255, 255, 255, 0.95);
  backdrop-filter: blur(20px);
  border-right: 1px solid rgba(255, 255, 255, 0.2);
  display: flex;
  flex-direction: column;
  box-shadow: var(--shadow-lg);
  position: relative;
  overflow: hidden;
}

/* 头部Logo区域 */
.sidebar-header {
  padding: var(--space-6) var(--space-4);
  background: var(--primary-gradient);
  color: var(--text-white);
  position: relative;
  overflow: hidden;
}

.sidebar-header::before {
  content: '';
  position: absolute;
  top: -50%;
  right: -50%;
  width: 200%;
  height: 200%;
  background: radial-gradient(circle, rgba(255,255,255,0.1) 0%, transparent 70%);
  animation: float 6s ease-in-out infinite;
}

.logo-container {
  display: flex;
  align-items: center;
  gap: var(--space-3);
  position: relative;
  z-index: 2;
}

.logo-icon {
  font-size: 2rem;
  animation: pulse 2s infinite;
}

.app-name {
  font-size: 1.5rem;
  font-weight: 700;
  margin: 0;
  text-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}

/* 模式切换器 */
.nav-switcher {
  display: flex;
  margin: var(--space-4);
  background: var(--bg-secondary);
  border-radius: var(--radius-full);
  padding: var(--space-1);
  box-shadow: var(--shadow-sm);
}

.nav-btn {
  flex: 1;
  background: transparent;
  border: none;
  padding: var(--space-3) var(--space-4);
  border-radius: var(--radius-full);
  cursor: pointer;
  transition: all var(--transition-normal);
  position: relative;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: var(--space-2);
  font-weight: 600;
  color: var(--text-secondary);
}

.nav-btn.active {
  background: var(--primary-gradient);
  color: var(--text-white);
  box-shadow: var(--shadow-md);
}

.nav-btn:hover:not(.active) {
  background: rgba(102, 126, 234, 0.1);
  color: var(--primary-color);
  transform: scale(1.02);
}

.nav-icon {
  font-size: 1.1rem;
}

.nav-text {
  font-size: 0.9rem;
}

.active-indicator {
  position: absolute;
  bottom: -2px;
  left: 50%;
  transform: translateX(-50%);
  width: 20px;
  height: 2px;
  background: var(--primary-color);
  border-radius: var(--radius-full);
  opacity: 0;
  transition: opacity var(--transition-normal);
}

.nav-btn.active .active-indicator {
  opacity: 1;
}

/* 操作区域 */
.action-section {
  padding: 0 var(--space-4);
  margin-bottom: var(--space-4);
}

/* 列表区域 */
.list-container {
  flex: 1;
  display: flex;
  flex-direction: column;
  min-height: 0;
  padding: 0 var(--space-4) var(--space-4);
}

.list-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: var(--space-4);
  padding-bottom: var(--space-2);
  border-bottom: 1px solid var(--bg-tertiary);
}

.list-title {
  font-size: 1rem;
  font-weight: 700;
  color: var(--text-primary);
  margin: 0;
}

.list-count {
  background: var(--primary-gradient);
  color: var(--text-white);
  font-size: 0.75rem;
  font-weight: 600;
  padding: var(--space-1) var(--space-2);
  border-radius: var(--radius-full);
  min-width: 20px;
  text-align: center;
}

.list-content {
  flex: 1;
  overflow-y: auto;
  scrollbar-width: thin;
}

/* 联系人列表 */
.contact-list {
  list-style: none;
  padding: 0;
  margin: 0;
}

.contact-item {
  display: flex;
  align-items: center;
  padding: var(--space-3);
  margin-bottom: var(--space-2);
  border-radius: var(--radius-lg);
  cursor: pointer;
  transition: all var(--transition-normal);
  background: var(--bg-primary);
  border: 1px solid transparent;
  position: relative;
  overflow: hidden;
}

.contact-item::before {
  content: '';
  position: absolute;
  top: 0;
  left: -100%;
  width: 100%;
  height: 100%;
  background: linear-gradient(90deg, transparent, rgba(102, 126, 234, 0.1), transparent);
  transition: left var(--transition-normal);
}

.contact-item:hover::before {
  left: 100%;
}

.contact-item:hover {
  background: linear-gradient(135deg, #f8fafc, #e2e8f0);
  transform: translateX(4px);
  box-shadow: var(--shadow-md);
  border-color: var(--bg-tertiary);
}

.contact-item.selected {
  background: linear-gradient(135deg, #e0e7ff, #c7d2fe);
  border-color: var(--primary-color);
  box-shadow: var(--shadow-md);
}

/* 头像区域 */
.item-avatar {
  position: relative;
  margin-right: var(--space-3);
}

.avatar-circle {
  width: 48px;
  height: 48px;
  border-radius: 50%;
  background: var(--primary-gradient);
  display: flex;
  align-items: center;
  justify-content: center;
  color: var(--text-white);
  font-size: 1.2rem;
  font-weight: 600;
  box-shadow: var(--shadow-sm);
  transition: all var(--transition-normal);
}

.contact-item:hover .avatar-circle {
  transform: scale(1.1);
  box-shadow: var(--shadow-md);
}

.avatar-emoji {
  font-size: 1.2rem;
}

.unread-badge {
  position: absolute;
  top: -4px;
  right: -4px;
  background: var(--error-color);
  color: var(--text-white);
  font-size: 0.7rem;
  font-weight: 700;
  width: 20px;
  height: 20px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  border: 2px solid var(--bg-primary);
  animation: pulse 1.5s infinite;
}

/* 内容区域 */
.item-content {
  flex: 1;
  min-width: 0;
}

.item-name {
  font-weight: 600;
  color: var(--text-primary);
  margin-bottom: var(--space-1);
  font-size: 0.95rem;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.item-status {
  font-size: 0.8rem;
  color: var(--text-secondary);
}

.status-blocked {
  color: var(--error-color);
  font-weight: 600;
}

.status-online {
  color: var(--success-color);
  font-weight: 500;
}

.status-members {
  color: var(--text-light);
}

/* 元信息区域 */
.item-meta {
  text-align: right;
  font-size: 0.75rem;
  color: var(--text-light);
  min-width: 60px;
}

.last-message {
  margin-bottom: var(--space-1);
  max-width: 100px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.last-time {
  font-weight: 500;
}

/* 空状态 */
.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: var(--space-8) var(--space-4);
  text-align: center;
  color: var(--text-light);
}

.empty-icon {
  font-size: 3rem;
  margin-bottom: var(--space-4);
  opacity: 0.5;
}

.empty-text {
  font-size: 0.9rem;
  margin: 0;
  opacity: 0.7;
}

/* 列表动画 */
.list-item-enter-active {
  transition: all var(--transition-normal);
}

.list-item-enter-from {
  opacity: 0;
  transform: translateX(-20px);
}

.list-item-leave-active {
  transition: all var(--transition-fast);
}

.list-item-leave-to {
  opacity: 0;
  transform: translateX(20px);
}

.list-item-move {
  transition: transform var(--transition-normal);
}

/* 动画关键帧 */
@keyframes float {
  0%, 100% {
    transform: translateY(0) rotate(0deg);
  }
  50% {
    transform: translateY(-10px) rotate(5deg);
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

/* 响应式设计 */
@media (max-width: 768px) {
  .modern-sidebar {
    width: 300px;
  }
  
  .sidebar-header {
    padding: var(--space-4) var(--space-3);
  }
  
  .app-name {
    font-size: 1.25rem;
  }
  
  .nav-switcher {
    margin: var(--space-3);
  }
  
  .list-container {
    padding: 0 var(--space-3) var(--space-3);
  }
  
  .contact-item {
    padding: var(--space-2);
  }
  
  .avatar-circle {
    width: 40px;
    height: 40px;
    font-size: 1rem;
  }
}

@media (max-width: 480px) {
  .modern-sidebar {
    width: 280px;
  }
  
  .item-meta {
    display: none;
  }
  
  .contact-item {
    padding: var(--space-2);
  }
  
  .avatar-circle {
    width: 36px;
    height: 36px;
  }
}
</style>
