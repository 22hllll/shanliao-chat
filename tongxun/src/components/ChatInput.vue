<template>
  <div class="chat-input-container">
    <!-- 背景装饰 -->
    <div class="input-bg">
      <div class="gradient-line"></div>
    </div>
    
    <!-- 输入区域 -->
    <div class="input-section">
      <!-- 左侧功能按钮 -->
      <div class="input-actions-left">
        <button class="emoji-btn" @click="toggleEmojiPicker" title="表情">
          <span class="btn-icon">😊</span>
        </button>
        
        <label class="file-upload-btn" title="上传文件">
          <span class="btn-icon">📁</span>
          <input type="file" @change="handleFileUpload" style="display: none;" />
        </label>
      </div>
      
      <!-- 输入框 -->
      <div class="input-wrapper">
        <textarea
          ref="messageInput"
          v-model="messageText"
          @keydown="handleKeyDown"
          @input="handleInput"
          :placeholder="inputPlaceholder"
          class="message-input"
          rows="1"
        ></textarea>
        
        <!-- 字数统计 -->
        <div v-if="showCharCount" class="char-count">
          {{ messageText.length }}/{{ maxLength }}
        </div>
      </div>
      
      <!-- 右侧发送按钮 -->
      <div class="input-actions-right">
        <button 
          class="send-btn" 
          :class="{ active: canSend }"
          @click="sendMessage"
          :disabled="!canSend"
          title="发送消息"
        >
          <span class="btn-icon">🚀</span>
        </button>
      </div>
    </div>
    
    <!-- 表情选择器 -->
    <transition name="emoji-fade">
      <div v-if="showEmojiPicker" class="emoji-picker">
        <div class="emoji-grid">
          <button 
            v-for="emoji in commonEmojis" 
            :key="emoji"
            @click="insertEmoji(emoji)"
            class="emoji-item"
          >
            {{ emoji }}
          </button>
        </div>
      </div>
    </transition>
  </div>
</template>

<script setup>
import { ref, computed, nextTick, watch } from 'vue';

const emit = defineEmits(['send', 'fileUpload']);

// 状态管理
const messageText = ref('');
const showEmojiPicker = ref(false);
const messageInput = ref(null);
const maxLength = 1000;

// 计算属性
const canSend = computed(() => {
  return messageText.value.trim().length > 0 && messageText.value.length <= maxLength;
});

const showCharCount = computed(() => {
  return messageText.value.length > maxLength * 0.8;
});

const inputPlaceholder = computed(() => {
  return '输入消息... (Enter 发送，Shift+Enter 换行)';
});

// 常用表情
const commonEmojis = [
  '😊', '😂', '😍', '😘', '😎', '😋',
  '🙄', '😭', '😡', '😱', '😌', '🤔',
  '👍', '👎', '👏', '👌', '❤️', '💔',
  '🚀', '🎉', '🔥', '✨', '🌈', '🎆'
];

// 监听消息文本变化，自动调整高度
watch(messageText, () => {
  nextTick(() => {
    adjustTextareaHeight();
  });
});

// 调整文本域高度
function adjustTextareaHeight() {
  if (messageInput.value) {
    messageInput.value.style.height = 'auto';
    const scrollHeight = messageInput.value.scrollHeight;
    const maxHeight = 120; // 最大高度
    messageInput.value.style.height = Math.min(scrollHeight, maxHeight) + 'px';
  }
}

// 处理键盘事件
function handleKeyDown(event) {
  if (event.key === 'Enter') {
    if (event.shiftKey) {
      // Shift+Enter 换行
      return;
    } else {
      // Enter 发送
      event.preventDefault();
      sendMessage();
    }
  }
}

// 处理输入事件
function handleInput() {
  // 限制最大字数
  if (messageText.value.length > maxLength) {
    messageText.value = messageText.value.substring(0, maxLength);
  }
}

// 发送消息
function sendMessage() {
  if (canSend.value) {
    const message = messageText.value.trim();
    emit('send', message);
    messageText.value = '';
    
    // 重置输入框高度
    nextTick(() => {
      adjustTextareaHeight();
    });
  }
}

// 切换表情选择器
function toggleEmojiPicker() {
  showEmojiPicker.value = !showEmojiPicker.value;
}

// 插入表情
function insertEmoji(emoji) {
  const cursorPos = messageInput.value?.selectionStart || messageText.value.length;
  const textBefore = messageText.value.substring(0, cursorPos);
  const textAfter = messageText.value.substring(cursorPos);
  messageText.value = textBefore + emoji + textAfter;
  
  // 设置光标位置
  nextTick(() => {
    if (messageInput.value) {
      const newPos = cursorPos + emoji.length;
      messageInput.value.setSelectionRange(newPos, newPos);
      messageInput.value.focus();
    }
  });
  
  showEmojiPicker.value = false;
}

// 处理文件上传
function handleFileUpload(event) {
  const file = event.target.files[0];
  if (file) {
    emit('fileUpload', file);
    // 清空文件输入
    event.target.value = '';
  }
}

// 点击外部关闭表情选择器
function handleClickOutside(event) {
  if (!event.target.closest('.emoji-picker') && !event.target.closest('.emoji-btn')) {
    showEmojiPicker.value = false;
  }
}

// 组件挂载时添加事件监听
document.addEventListener('click', handleClickOutside);

// 组件卸载时移除事件监听
function cleanup() {
  document.removeEventListener('click', handleClickOutside);
}

// 组件卸载时清理
import { onBeforeUnmount } from 'vue';
onBeforeUnmount(cleanup);
</script>

<style scoped>
/* 聊天输入样式 */
.chat-input-container {
  position: relative;
  background: rgba(255, 255, 255, 0.95);
  backdrop-filter: blur(20px);
  border-top: 1px solid rgba(255, 255, 255, 0.2);
  box-shadow: var(--shadow-lg);
}

/* 背景装饰 */
.input-bg {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  height: 2px;
  z-index: 1;
}

.gradient-line {
  width: 100%;
  height: 100%;
  background: var(--primary-gradient);
  opacity: 0.6;
}

/* 输入区域 */
.input-section {
  position: relative;
  z-index: 2;
  display: flex;
  align-items: flex-end;
  gap: var(--space-3);
  padding: var(--space-4) var(--space-6);
  min-height: 80px;
}

/* 左侧操作按钮 */
.input-actions-left {
  display: flex;
  gap: var(--space-2);
  align-items: flex-end;
  padding-bottom: var(--space-1);
}

.emoji-btn,
.file-upload-btn {
  background: var(--bg-secondary);
  border: none;
  border-radius: 50%;
  width: 44px;
  height: 44px;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: all var(--transition-normal);
  color: var(--text-secondary);
  position: relative;
  overflow: hidden;
}

.emoji-btn::before,
.file-upload-btn::before {
  content: '';
  position: absolute;
  top: 50%;
  left: 50%;
  width: 0;
  height: 0;
  background: var(--primary-gradient);
  border-radius: 50%;
  transition: all var(--transition-fast);
  transform: translate(-50%, -50%);
  opacity: 0.1;
}

.emoji-btn:hover::before,
.file-upload-btn:hover::before {
  width: 100%;
  height: 100%;
}

.emoji-btn:hover,
.file-upload-btn:hover {
  color: var(--primary-color);
  transform: translateY(-2px) scale(1.05);
  box-shadow: var(--shadow-md);
}

.btn-icon {
  font-size: 1.3rem;
  z-index: 1;
  position: relative;
  transition: transform var(--transition-fast);
}

.emoji-btn:hover .btn-icon,
.file-upload-btn:hover .btn-icon {
  transform: scale(1.1);
}

/* 输入框包装 */
.input-wrapper {
  flex: 1;
  position: relative;
  background: var(--bg-primary);
  border: 2px solid var(--bg-tertiary);
  border-radius: var(--radius-lg);
  transition: all var(--transition-normal);
}

.input-wrapper:focus-within {
  border-color: var(--primary-color);
  box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
  transform: scale(1.02);
}

/* 消息输入框 */
.message-input {
  width: 100%;
  padding: var(--space-3) var(--space-4);
  border: none;
  outline: none;
  background: transparent;
  font-size: 1rem;
  line-height: 1.5;
  color: var(--text-primary);
  resize: none;
  overflow-y: auto;
  scrollbar-width: thin;
  font-family: inherit;
  transition: all var(--transition-fast);
}

.message-input::placeholder {
  color: var(--text-light);
  opacity: 0.8;
}

.message-input:focus::placeholder {
  opacity: 0.5;
  transform: translateY(-2px);
}

/* 字数统计 */
.char-count {
  position: absolute;
  bottom: var(--space-1);
  right: var(--space-2);
  font-size: 0.75rem;
  color: var(--text-light);
  background: rgba(255, 255, 255, 0.8);
  padding: var(--space-1) var(--space-2);
  border-radius: var(--radius-sm);
  backdrop-filter: blur(5px);
}

/* 发送按钮 */
.send-btn {
  background: var(--bg-tertiary);
  border: none;
  border-radius: 50%;
  width: 52px;
  height: 52px;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: all var(--transition-normal);
  color: var(--text-light);
  position: relative;
  overflow: hidden;
  margin-bottom: var(--space-1);
}

.send-btn:disabled {
  cursor: not-allowed;
  opacity: 0.5;
}

.send-btn.active {
  background: var(--primary-gradient);
  color: var(--text-white);
  box-shadow: var(--shadow-md);
}

.send-btn.active:hover {
  transform: translateY(-3px) scale(1.1);
  box-shadow: var(--shadow-xl);
}

.send-btn.active .btn-icon {
  animation: rocket 0.3s ease-out;
}

/* 表情选择器 */
.emoji-picker {
  position: absolute;
  bottom: 100%;
  left: var(--space-6);
  background: var(--bg-primary);
  border: 1px solid var(--bg-tertiary);
  border-radius: var(--radius-lg);
  padding: var(--space-4);
  box-shadow: var(--shadow-xl);
  backdrop-filter: blur(20px);
  z-index: 1000;
  margin-bottom: var(--space-2);
}

.emoji-grid {
  display: grid;
  grid-template-columns: repeat(6, 1fr);
  gap: var(--space-2);
  max-width: 240px;
}

.emoji-item {
  background: transparent;
  border: none;
  padding: var(--space-2);
  border-radius: var(--radius-md);
  cursor: pointer;
  font-size: 1.5rem;
  transition: all var(--transition-fast);
  display: flex;
  align-items: center;
  justify-content: center;
  aspect-ratio: 1;
}

.emoji-item:hover {
  background: var(--bg-secondary);
  transform: scale(1.2);
}

/* 动画 */
.emoji-fade-enter-active,
.emoji-fade-leave-active {
  transition: all var(--transition-normal);
}

.emoji-fade-enter-from {
  opacity: 0;
  transform: translateY(10px) scale(0.9);
}

.emoji-fade-leave-to {
  opacity: 0;
  transform: translateY(-10px) scale(0.9);
}

@keyframes rocket {
  0% {
    transform: scale(1) rotate(0deg);
  }
  50% {
    transform: scale(1.2) rotate(-10deg);
  }
  100% {
    transform: scale(1) rotate(0deg);
  }
}

/* 响应式设计 */
@media (max-width: 768px) {
  .input-section {
    padding: var(--space-3) var(--space-4);
    gap: var(--space-2);
    min-height: 70px;
  }
  
  .emoji-btn,
  .file-upload-btn {
    width: 40px;
    height: 40px;
  }
  
  .btn-icon {
    font-size: 1.2rem;
  }
  
  .send-btn {
    width: 48px;
    height: 48px;
  }
  
  .message-input {
    font-size: 0.95rem;
    padding: var(--space-2) var(--space-3);
  }
  
  .emoji-picker {
    left: var(--space-4);
    right: var(--space-4);
    max-width: none;
  }
  
  .emoji-grid {
    grid-template-columns: repeat(8, 1fr);
  }
}

@media (max-width: 480px) {
  .input-section {
    padding: var(--space-2) var(--space-3);
    min-height: 65px;
  }
  
  .input-actions-left {
    gap: var(--space-1);
  }
  
  .emoji-btn,
  .file-upload-btn {
    width: 36px;
    height: 36px;
  }
  
  .btn-icon {
    font-size: 1.1rem;
  }
  
  .send-btn {
    width: 44px;
    height: 44px;
  }
  
  .emoji-grid {
    grid-template-columns: repeat(6, 1fr);
    gap: var(--space-1);
  }
  
  .emoji-item {
    font-size: 1.3rem;
    padding: var(--space-1);
  }
}
</style>