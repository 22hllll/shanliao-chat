<template>
  <div class="chat-messages">
    <!-- 背景装饰 -->
    <div class="messages-bg">
      <div class="bg-pattern"></div>
    </div>
    
    <!-- 消息列表 -->
    <div class="messages-container">
      <transition-group name="message" tag="div" class="message-list">
        <div 
          v-for="(msg, index) in messages" 
          :key="index"
          :class="['message-item', { 'own-message': msg.isMine }]"
        >
          <!-- 消息气泡 -->
          <div class="message-bubble">
            <div class="message-content">
              <template v-if="isFileMessage(msg)">
                <div class="file-message">
                  <div class="file-icon">📁</div>
                  <div class="file-info">
                    <div class="file-name">{{ getFileName(msg) }}</div>
                    <div class="file-size">{{ getFileSize(msg) }}</div>
                  </div>
                  <button class="file-download" @click="downloadFile(msg)">
                    ⬇️
                  </button>
                </div>
              </template>
              <template v-else>
                <p class="message-text">{{ msg }}</p>
              </template>
            </div>
            
            <!-- 消息时间 -->
            <div class="message-time">
              {{ formatMessageTime(index) }}
            </div>
          </div>
          
          <!-- 消息状态 -->
          <div v-if="msg.isMine" class="message-status">
            <span class="status-indicator">✓</span>
          </div>
        </div>
      </transition-group>
      
      <!-- 空状态 -->
      <div v-if="messages.length === 0" class="empty-messages">
        <div class="empty-icon">💬</div>
        <p class="empty-text">开始一段新的对话吧！</p>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue';

const props = defineProps({ 
  messages: {
    type: Array,
    default: () => []
  }
});

// 判断是否为文件消息
function isFileMessage(msg) {
  return typeof msg === 'object' && msg.type === 'file';
}

// 获取文件名
function getFileName(msg) {
  return msg.fileName || '未知文件';
}

// 获取文件大小
function getFileSize(msg) {
  if (msg.fileSize) {
    const size = msg.fileSize;
    if (size < 1024) return `${size} B`;
    if (size < 1024 * 1024) return `${(size / 1024).toFixed(1)} KB`;
    return `${(size / (1024 * 1024)).toFixed(1)} MB`;
  }
  return '未知大小';
}

// 下载文件
function downloadFile(msg) {
  console.log('下载文件:', msg);
  // 这里实现下载逻辑
}

// 格式化消息时间
function formatMessageTime(index) {
  const now = new Date();
  const messageTime = new Date(now.getTime() - (props.messages.length - index) * 2 * 60 * 1000);
  return messageTime.toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' });
}
</script>

<style scoped>
/* 聊天消息样式 */
.chat-messages {
  position: relative;
  height: 100%;
  overflow: hidden;
}

/* 背景装饰 */
.messages-bg {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  z-index: 0;
}

.bg-pattern {
  width: 100%;
  height: 100%;
  background: linear-gradient(135deg, #f8fafc 0%, #e2e8f0 100%);
  background-image: 
    radial-gradient(circle at 20% 80%, rgba(102, 126, 234, 0.05) 0%, transparent 50%),
    radial-gradient(circle at 80% 20%, rgba(118, 75, 162, 0.05) 0%, transparent 50%);
}

/* 消息容器 */
.messages-container {
  position: relative;
  z-index: 1;
  height: 100%;
  overflow-y: auto;
  padding: var(--space-4);
  scrollbar-width: thin;
}

.message-list {
  display: flex;
  flex-direction: column;
  gap: var(--space-3);
  min-height: 100%;
}

/* 消息项 */
.message-item {
  display: flex;
  align-items: flex-end;
  gap: var(--space-2);
  animation: messageSlideIn var(--transition-normal) ease-out;
}

.message-item.own-message {
  flex-direction: row-reverse;
  align-self: flex-end;
}

/* 消息气泡 */
.message-bubble {
  max-width: 70%;
  min-width: 0;
  width: auto;
  display: inline-block;
  background: var(--bg-primary);
  border-radius: var(--radius-lg);
  padding: var(--space-3) var(--space-4);
  box-shadow: var(--shadow-sm);
  position: relative;
  transition: all var(--transition-normal);
  border: 1px solid var(--bg-tertiary);
}

.own-message .message-bubble {
  background: var(--primary-gradient);
  color: var(--text-white);
  border: none;
}

.message-bubble:hover {
  transform: scale(1.02);
  box-shadow: var(--shadow-md);
}

/* 消息尾巴 */
.message-bubble::before {
  content: '';
  position: absolute;
  bottom: 8px;
  width: 0;
  height: 0;
  border: 8px solid transparent;
}

.message-item:not(.own-message) .message-bubble::before {
  left: -15px;
  border-right-color: var(--bg-primary);
  border-left: none;
}

.own-message .message-bubble::before {
  right: -15px;
  border-left-color: var(--primary-color);
  border-right: none;
}

/* 消息内容 */
.message-content {
  margin-bottom: var(--space-2);
}

.message-text {
  margin: 0;
  line-height: 1.5;
  word-wrap: break-word;
  font-size: 0.95rem;
}

.own-message .message-text {
  color: var(--text-white);
}

/* 文件消息 */
.file-message {
  display: flex;
  align-items: center;
  gap: var(--space-3);
  padding: var(--space-2);
  background: rgba(255, 255, 255, 0.1);
  border-radius: var(--radius-md);
  border: 1px solid rgba(255, 255, 255, 0.2);
}

.file-icon {
  font-size: 2rem;
  opacity: 0.8;
}

.file-info {
  flex: 1;
  min-width: 0;
}

.file-name {
  font-weight: 600;
  font-size: 0.9rem;
  margin-bottom: var(--space-1);
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.file-size {
  font-size: 0.8rem;
  opacity: 0.7;
}

.file-download {
  background: rgba(255, 255, 255, 0.2);
  border: none;
  border-radius: 50%;
  width: 36px;
  height: 36px;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: all var(--transition-fast);
  font-size: 1.2rem;
}

.file-download:hover {
  background: rgba(255, 255, 255, 0.3);
  transform: scale(1.1);
}

/* 消息时间 */
.message-time {
  font-size: 0.75rem;
  opacity: 0.6;
  text-align: right;
}

.own-message .message-time {
  color: rgba(255, 255, 255, 0.8);
}

/* 消息状态 */
.message-status {
  display: flex;
  align-items: flex-end;
  margin-bottom: var(--space-1);
}

.status-indicator {
  color: var(--success-color);
  font-size: 0.8rem;
  font-weight: 700;
}

/* 空状态 */
.empty-messages {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 100%;
  text-align: center;
  color: var(--text-light);
}

.empty-icon {
  font-size: 4rem;
  margin-bottom: var(--space-4);
  opacity: 0.5;
}

.empty-text {
  font-size: 1.1rem;
  margin: 0;
  opacity: 0.7;
}

/* 消息动画 */
.message-enter-active {
  transition: all var(--transition-normal);
}

.message-enter-from {
  opacity: 0;
  transform: translateY(20px) scale(0.9);
}

.message-leave-active {
  transition: all var(--transition-fast);
}

.message-leave-to {
  opacity: 0;
  transform: translateY(-10px) scale(0.9);
}

@keyframes messageSlideIn {
  from {
    opacity: 0;
    transform: translateY(20px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

/* 响应式设计 */
@media (max-width: 768px) {
  .messages-container {
    padding: var(--space-3);
  }
  
  .message-bubble {
    max-width: 85%;
    padding: var(--space-2) var(--space-3);
  }
  
  .message-text {
    font-size: 0.9rem;
  }
  
  .file-message {
    padding: var(--space-2);
    gap: var(--space-2);
  }
  
  .file-icon {
    font-size: 1.5rem;
  }
}

@media (max-width: 480px) {
  .message-bubble {
    max-width: 90%;
  }
  
  .empty-icon {
    font-size: 3rem;
  }
  
  .empty-text {
    font-size: 1rem;
  }
}
</style>