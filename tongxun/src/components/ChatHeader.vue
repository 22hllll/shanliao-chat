<template>
  <div class="chat-header">
    <!-- 背景装饰 -->
    <div class="header-bg">
      <div class="gradient-overlay"></div>
      <div class="floating-particles">
        <div class="particle" v-for="i in 6" :key="i" :style="{ '--delay': i * 0.5 + 's' }"></div>
      </div>
    </div>
    
    <!-- 头部内容 -->
    <div class="header-content">
      <!-- 左侧信息 -->
      <div class="chat-info">
        <div class="avatar-section">
          <div class="chat-avatar">
            <span class="avatar-icon">
              {{ chat?.type === 'group' ? '👥' : '👤' }}
            </span>
            <div class="online-indicator" v-if="chat?.isOnline"></div>
          </div>
        </div>
        
        <div class="name-section">
          <h3 class="chat-name" @click="handleNameClick">
            {{ chatDisplayName }}
          </h3>
          <p class="chat-status">
            {{ chatStatus }}
          </p>
        </div>
      </div>
      
      <!-- 右侧操作按钮 -->
      <div class="header-actions">
        <button class="action-btn" @click="startVideoCall" title="视频通话">
          <span class="btn-icon">📹</span>
        </button>
        <button class="action-btn" @click="startAudioCall" title="语音通话">
          <span class="btn-icon">📞</span>
        </button>
        <button class="action-btn" @click="openChatSettings" title="聊天设置">
          <span class="btn-icon">⚙️</span>
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue';

const props = defineProps({ 
  chat: {
    type: Object,
    default: () => null
  }
});

const emit = defineEmits(['nameClick', 'videoCall', 'audioCall', 'openSettings']);

// 聊天显示名称
const chatDisplayName = computed(() => {
  if (!props.chat) return '选择一个聊天';
  return props.chat.name || props.chat.nickname || props.chat.username || '未知用户';
});

// 聊天状态
const chatStatus = computed(() => {
  if (!props.chat) return '欢迎使用通讯';
  
  if (props.chat.type === 'group') {
    return `${props.chat.memberCount || 0} 人在线`;
  }
  
  if (props.chat.isOnline) {
    return '在线';
  }
  
  if (props.chat.lastSeen) {
    return `最后在线: ${formatLastSeen(props.chat.lastSeen)}`;
  }
  
  return '离线';
});

// 处理名称点击
function handleNameClick() {
  if (props.chat) {
    emit('nameClick', props.chat);
  }
}

// 启动视频通话
function startVideoCall() {
  if (props.chat && props.chat.type !== 'group') {
    emit('videoCall', props.chat);
  }
}

// 启动语音通话
function startAudioCall() {
  if (props.chat && props.chat.type !== 'group') {
    emit('audioCall', props.chat);
  }
}

// 打开聊天设置
function openChatSettings() {
  if (props.chat) {
    emit('openSettings', props.chat);
  }
}

// 格式化最后在线时间
function formatLastSeen(lastSeen) {
  const now = new Date();
  const lastSeenDate = new Date(lastSeen);
  const diff = now - lastSeenDate;
  
  if (diff < 60 * 1000) {
    return '刚刚';
  } else if (diff < 60 * 60 * 1000) {
    return `${Math.floor(diff / (60 * 1000))}分钟前`;
  } else if (diff < 24 * 60 * 60 * 1000) {
    return `${Math.floor(diff / (60 * 60 * 1000))}小时前`;
  } else {
    return lastSeenDate.toLocaleDateString('zh-CN');
  }
}
</script>

<style scoped>
/* 聊天头部样式 */
.chat-header {
  position: relative;
  height: 80px;
  background: var(--primary-gradient);
  color: var(--text-white);
  overflow: hidden;
  z-index: 10;
  box-shadow: var(--shadow-lg);
}

/* 背景装饰 */
.header-bg {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  z-index: 1;
}

.gradient-overlay {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: linear-gradient(135deg, 
    rgba(102, 126, 234, 0.9) 0%, 
    rgba(118, 75, 162, 0.9) 100%);
  opacity: 0.8;
}

.floating-particles {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
}

.particle {
  position: absolute;
  width: 4px;
  height: 4px;
  background: rgba(255, 255, 255, 0.3);
  border-radius: 50%;
  animation: float 6s ease-in-out infinite;
  animation-delay: var(--delay);
}

.particle:nth-child(1) { top: 20%; left: 10%; }
.particle:nth-child(2) { top: 60%; left: 20%; }
.particle:nth-child(3) { top: 40%; left: 70%; }
.particle:nth-child(4) { top: 80%; left: 80%; }
.particle:nth-child(5) { top: 30%; left: 50%; }
.particle:nth-child(6) { top: 70%; left: 30%; }

/* 头部内容 */
.header-content {
  position: relative;
  z-index: 2;
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 var(--space-6);
}

/* 聊天信息 */
.chat-info {
  display: flex;
  align-items: center;
  gap: var(--space-4);
  flex: 1;
  min-width: 0;
}

/* 头像区域 */
.avatar-section {
  position: relative;
}

.chat-avatar {
  width: 50px;
  height: 50px;
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.2);
  backdrop-filter: blur(10px);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 1.5rem;
  border: 2px solid rgba(255, 255, 255, 0.3);
  transition: all var(--transition-normal);
  cursor: pointer;
}

.chat-avatar:hover {
  transform: scale(1.05);
  background: rgba(255, 255, 255, 0.3);
}

.avatar-icon {
  filter: drop-shadow(0 1px 2px rgba(0, 0, 0, 0.2));
}

.online-indicator {
  position: absolute;
  bottom: 2px;
  right: 2px;
  width: 14px;
  height: 14px;
  background: var(--success-color);
  border-radius: 50%;
  border: 2px solid var(--text-white);
  animation: pulse 2s infinite;
}

/* 名称区域 */
.name-section {
  flex: 1;
  min-width: 0;
}

.chat-name {
  margin: 0 0 var(--space-1);
  font-size: 1.2rem;
  font-weight: 700;
  cursor: pointer;
  transition: all var(--transition-fast);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  text-shadow: 0 1px 2px rgba(0, 0, 0, 0.1);
}

.chat-name:hover {
  text-shadow: 0 2px 4px rgba(0, 0, 0, 0.2);
  transform: translateY(-1px);
}

.chat-status {
  margin: 0;
  font-size: 0.85rem;
  opacity: 0.9;
  font-weight: 500;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

/* 头部操作按钮 */
.header-actions {
  display: flex;
  gap: var(--space-2);
  align-items: center;
}

.action-btn {
  background: rgba(255, 255, 255, 0.2);
  backdrop-filter: blur(10px);
  border: none;
  border-radius: 50%;
  width: 44px;
  height: 44px;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: all var(--transition-normal);
  color: var(--text-white);
  position: relative;
  overflow: hidden;
}

.action-btn::before {
  content: '';
  position: absolute;
  top: 50%;
  left: 50%;
  width: 0;
  height: 0;
  background: rgba(255, 255, 255, 0.3);
  border-radius: 50%;
  transition: all var(--transition-fast);
  transform: translate(-50%, -50%);
}

.action-btn:hover::before {
  width: 100%;
  height: 100%;
}

.action-btn:hover {
  background: rgba(255, 255, 255, 0.3);
  transform: translateY(-2px) scale(1.05);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.2);
}

.action-btn:active {
  transform: translateY(0) scale(0.95);
}

.btn-icon {
  font-size: 1.2rem;
  z-index: 1;
  position: relative;
  filter: drop-shadow(0 1px 2px rgba(0, 0, 0, 0.1));
}

/* 动画关键帧 */
@keyframes float {
  0%, 100% {
    transform: translateY(0) scale(1);
    opacity: 0.3;
  }
  50% {
    transform: translateY(-10px) scale(1.2);
    opacity: 0.8;
  }
}

@keyframes pulse {
  0%, 100% {
    transform: scale(1);
    opacity: 1;
  }
  50% {
    transform: scale(1.2);
    opacity: 0.8;
  }
}

/* 响应式设计 */
@media (max-width: 768px) {
  .chat-header {
    height: 70px;
  }
  
  .header-content {
    padding: 0 var(--space-4);
  }
  
  .chat-avatar {
    width: 44px;
    height: 44px;
    font-size: 1.3rem;
  }
  
  .chat-name {
    font-size: 1.1rem;
  }
  
  .chat-status {
    font-size: 0.8rem;
  }
  
  .action-btn {
    width: 40px;
    height: 40px;
  }
  
  .btn-icon {
    font-size: 1.1rem;
  }
  
  .header-actions {
    gap: var(--space-1);
  }
}

@media (max-width: 480px) {
  .chat-header {
    height: 65px;
  }
  
  .header-content {
    padding: 0 var(--space-3);
  }
  
  .chat-info {
    gap: var(--space-3);
  }
  
  .chat-avatar {
    width: 40px;
    height: 40px;
    font-size: 1.2rem;
  }
  
  .action-btn {
    width: 36px;
    height: 36px;
  }
  
  .btn-icon {
    font-size: 1rem;
  }
  
  .particle {
    display: none;
  }
}
</style>
