<template>
  <transition name="call-dialog">
    <div class="incoming-call-overlay">
      <div class="call-dialog-container">
        <!-- 背景动画 -->
        <div class="dialog-bg">
          <div class="ripple" v-for="i in 3" :key="i" :style="{ '--delay': i * 0.5 + 's' }"></div>
        </div>
        
        <!-- 对话框内容 -->
        <div class="call-dialog-content">
          <!-- 来电人信息 -->
          <div class="caller-info">
            <div class="caller-avatar">
              <div class="avatar-ring"></div>
              <span class="avatar-icon">📞</span>
            </div>
            <h3 class="caller-name">{{ caller }}</h3>
            <p class="call-type">邀请您进行语音通话</p>
          </div>
          
          <!-- 操作按钮 -->
          <div class="call-actions">
            <button class="call-btn reject-btn" @click="$emit('reject')">
              <span class="btn-icon">❌</span>
              <span class="btn-text">拒绝</span>
            </button>
            
            <button class="call-btn accept-btn" @click="$emit('accept')">
              <span class="btn-icon">✅</span>
              <span class="btn-text">接听</span>
            </button>
          </div>
        </div>
      </div>
    </div>
  </transition>
</template>

<script setup>
defineProps({
  caller: { type: String, default: '未知用户' }
});
</script>

<style scoped>
.incoming-call-overlay {
  position: fixed;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background: rgba(0, 0, 0, 0.8);
  backdrop-filter: blur(10px);
  display: flex;
  justify-content: center;
  align-items: center;
  z-index: 9999;
}

.call-dialog-container {
  position: relative;
  background: var(--bg-primary);
  border-radius: var(--radius-xl);
  padding: var(--space-8);
  box-shadow: var(--shadow-xl);
  text-align: center;
  overflow: hidden;
  min-width: 300px;
}

.dialog-bg {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  pointer-events: none;
}

.ripple {
  position: absolute;
  top: 50%;
  left: 50%;
  width: 200px;
  height: 200px;
  border: 2px solid var(--primary-color);
  border-radius: 50%;
  transform: translate(-50%, -50%);
  animation: ripple 2s ease-out infinite;
  animation-delay: var(--delay);
  opacity: 0.3;
}

.call-dialog-content {
  position: relative;
  z-index: 2;
}

.caller-info {
  margin-bottom: var(--space-6);
}

.caller-avatar {
  position: relative;
  display: inline-block;
  margin-bottom: var(--space-4);
}

.avatar-ring {
  width: 100px;
  height: 100px;
  border: 3px solid var(--primary-color);
  border-radius: 50%;
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  animation: ring 1.5s ease-in-out infinite;
}

.avatar-icon {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 80px;
  height: 80px;
  background: var(--primary-gradient);
  border-radius: 50%;
  color: var(--text-white);
  font-size: 2.5rem;
  box-shadow: var(--shadow-lg);
}

.caller-name {
  font-size: 1.5rem;
  font-weight: 700;
  color: var(--text-primary);
  margin: 0 0 var(--space-2);
}

.call-type {
  color: var(--text-secondary);
  margin: 0;
  font-size: 1rem;
}

.call-actions {
  display: flex;
  gap: var(--space-4);
  justify-content: center;
}

.call-btn {
  background: var(--bg-secondary);
  border: none;
  border-radius: 50%;
  width: 70px;
  height: 70px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: all var(--transition-normal);
  gap: var(--space-1);
}

.reject-btn {
  background: linear-gradient(135deg, #ef4444, #dc2626);
  color: var(--text-white);
}

.accept-btn {
  background: linear-gradient(135deg, #10b981, #059669);
  color: var(--text-white);
}

.call-btn:hover {
  transform: scale(1.1);
  box-shadow: var(--shadow-lg);
}

.btn-icon {
  font-size: 1.5rem;
}

.btn-text {
  font-size: 0.75rem;
  font-weight: 600;
}

@keyframes ripple {
  0% {
    transform: translate(-50%, -50%) scale(0.3);
    opacity: 0.8;
  }
  100% {
    transform: translate(-50%, -50%) scale(1.5);
    opacity: 0;
  }
}

@keyframes ring {
  0%, 100% {
    transform: translate(-50%, -50%) scale(1);
  }
  50% {
    transform: translate(-50%, -50%) scale(1.1);
  }
}

.call-dialog-enter-active {
  transition: all 0.4s ease-out;
}

.call-dialog-leave-active {
  transition: all 0.3s ease-in;
}

.call-dialog-enter-from {
  opacity: 0;
  transform: scale(0.8);
}

.call-dialog-leave-to {
  opacity: 0;
  transform: scale(0.9);
}
</style>
