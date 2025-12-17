<template>
  <div class="friend-actions-container">
    <div class="actions-header">
      <h4 class="actions-title">
        <span class="title-icon">⚙️</span>
        好友操作
      </h4>
    </div>
    
    <div class="actions-grid">
      <button 
        class="action-button delete-btn"
        @click="$emit('remove')"
        :disabled="!current"
      >
        <span class="btn-icon">🗑️</span>
        <span class="btn-text">删除好友</span>
      </button>
      
      <button 
        class="action-button block-btn"
        @click="$emit('toggle-block')"
        :disabled="!current"
        :class="{ 'unblock': current?.blacklisted }"
      >
        <span class="btn-icon">
          {{ current?.blacklisted ? '✅' : '🚫' }}
        </span>
        <span class="btn-text">
          {{ current?.blacklisted ? '取消拉黑' : '拉黑好友' }}
        </span>
      </button>
    </div>
    
    <!-- 当前选中的好友信息 -->
    <transition name="friend-info">
      <div v-if="current" class="selected-friend-info">
        <div class="friend-preview">
          <div class="friend-avatar">
            <span class="avatar-emoji">👤</span>
          </div>
          <div class="friend-details">
            <div class="friend-name">{{ current.nickname || current.username }}</div>
            <div class="friend-status">
              <span :class="['status-dot', { online: current.is_online, blocked: current.blacklisted }]"></span>
              {{ getStatusText() }}
            </div>
          </div>
        </div>
      </div>
    </transition>
  </div>
</template>

<script setup>
const props = defineProps({
  current: Object,
  mode: String
});

// 获取状态文本
function getStatusText() {
  if (!props.current) return '';
  
  if (props.current.blacklisted) {
    return '已拉黑';
  }
  
  if (props.current.is_online) {
    return '在线';
  }
  
  return '离线';
}
</script>

<style scoped>
/* 好友操作组件样式 */
.friend-actions-container {
  background: var(--bg-primary);
  border-radius: var(--radius-lg);
  padding: var(--space-4);
  border: 1px solid var(--bg-tertiary);
  margin-top: var(--space-4);
}

/* 操作头部 */
.actions-header {
  margin-bottom: var(--space-4);
  padding-bottom: var(--space-3);
  border-bottom: 1px solid var(--bg-tertiary);
}

.actions-title {
  margin: 0;
  font-size: 1rem;
  font-weight: 600;
  color: var(--text-primary);
  display: flex;
  align-items: center;
  gap: var(--space-2);
}

.title-icon {
  font-size: 1.1rem;
}

/* 操作按钮网格 */
.actions-grid {
  display: flex;
  flex-direction: column;
  gap: var(--space-3);
  margin-bottom: var(--space-4);
}

/* 操作按钮 */
.action-button {
  background: var(--bg-secondary);
  border: 2px solid var(--bg-tertiary);
  border-radius: var(--radius-lg);
  padding: var(--space-3) var(--space-4);
  cursor: pointer;
  transition: all var(--transition-normal);
  display: flex;
  align-items: center;
  gap: var(--space-2);
  font-weight: 600;
  color: var(--text-primary);
  position: relative;
  overflow: hidden;
}

.action-button::before {
  content: '';
  position: absolute;
  top: 0;
  left: -100%;
  width: 100%;
  height: 100%;
  background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.2), transparent);
  transition: left var(--transition-normal);
}

.action-button:hover::before {
  left: 100%;
}

.action-button:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: var(--shadow-md);
}

.action-button:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

/* 删除按钮 */
.delete-btn {
  border-color: #fee2e2;
  background: linear-gradient(135deg, #fef2f2, #fee2e2);
  color: var(--error-color);
}

.delete-btn:hover:not(:disabled) {
  border-color: var(--error-color);
  background: linear-gradient(135deg, #fee2e2, #fecaca);
}

/* 拉黑/取消拉黑按钮 */
.block-btn {
  border-color: #fef3c7;
  background: linear-gradient(135deg, #fffbeb, #fef3c7);
  color: var(--warning-color);
}

.block-btn:hover:not(:disabled) {
  border-color: var(--warning-color);
  background: linear-gradient(135deg, #fef3c7, #fed7aa);
}

.block-btn.unblock {
  border-color: #dcfce7;
  background: linear-gradient(135deg, #f0fdf4, #dcfce7);
  color: var(--success-color);
}

.block-btn.unblock:hover:not(:disabled) {
  border-color: var(--success-color);
  background: linear-gradient(135deg, #dcfce7, #bbf7d0);
}

.btn-icon {
  font-size: 1.1rem;
}

.btn-text {
  flex: 1;
  text-align: left;
}

/* 选中好友信息 */
.selected-friend-info {
  background: linear-gradient(135deg, #f8fafc, #e2e8f0);
  border-radius: var(--radius-lg);
  padding: var(--space-4);
  border: 1px solid var(--bg-tertiary);
}

.friend-preview {
  display: flex;
  align-items: center;
  gap: var(--space-3);
}

.friend-avatar {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  background: var(--primary-gradient);
  display: flex;
  align-items: center;
  justify-content: center;
  color: var(--text-white);
  font-size: 1.2rem;
  box-shadow: var(--shadow-sm);
}

.friend-details {
  flex: 1;
  min-width: 0;
}

.friend-name {
  font-weight: 600;
  color: var(--text-primary);
  margin-bottom: var(--space-1);
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.friend-status {
  display: flex;
  align-items: center;
  gap: var(--space-2);
  font-size: 0.85rem;
  color: var(--text-secondary);
}

.status-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: var(--text-light);
  transition: all var(--transition-normal);
}

.status-dot.online {
  background: var(--success-color);
  box-shadow: 0 0 0 2px rgba(16, 185, 129, 0.3);
  animation: pulse 2s infinite;
}

.status-dot.blocked {
  background: var(--error-color);
}

/* 动画 */
.friend-info-enter-active,
.friend-info-leave-active {
  transition: all var(--transition-normal);
}

.friend-info-enter-from {
  opacity: 0;
  transform: translateY(-10px) scale(0.95);
}

.friend-info-leave-to {
  opacity: 0;
  transform: translateY(10px) scale(0.95);
}

@keyframes pulse {
  0%, 100% {
    transform: scale(1);
  }
  50% {
    transform: scale(1.3);
  }
}

/* 响应式设计 */
@media (max-width: 768px) {
  .friend-actions-container {
    padding: var(--space-3);
  }
  
  .actions-grid {
    gap: var(--space-2);
  }
  
  .action-button {
    padding: var(--space-2) var(--space-3);
  }
  
  .btn-text {
    font-size: 0.9rem;
  }
  
  .friend-avatar {
    width: 36px;
    height: 36px;
    font-size: 1.1rem;
  }
}

@media (max-width: 480px) {
  .actions-grid {
    gap: var(--space-2);
  }
  
  .action-button {
    padding: var(--space-2);
  }
  
  .btn-icon {
    font-size: 1rem;
  }
  
  .btn-text {
    font-size: 0.85rem;
  }
}
</style>
