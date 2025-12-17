<template>
  <transition name="dialog-fade">
    <div v-if="visible" class="dialog-overlay" @click="handleOverlayClick">
      <div class="modern-dialog" @click.stop>
        <!-- 对话框头部 -->
        <div class="dialog-header">
          <div class="header-content">
            <div class="header-icon">👥</div>
            <div class="header-text">
              <h3 class="dialog-title">添加好友</h3>
              <p class="dialog-subtitle">通过用户ID搜索并添加新好友</p>
            </div>
          </div>
          <button class="close-btn" @click="$emit('close')">
            <span class="close-icon">✕</span>
          </button>
        </div>

        <!-- 对话框内容 -->
        <div class="dialog-body">
          <!-- 搜索区域 -->
          <div class="search-section">
            <div class="search-field">
              <div class="input-wrapper">
                <span class="input-icon">🔍</span>
                <input 
                  v-model="inputId" 
                  type="text" 
                  placeholder="请输入用户ID"
                  class="search-input"
                  @keyup.enter="queryUser"
                />
                <button 
                  @click="queryUser" 
                  :disabled="!inputId.trim()"
                  class="search-btn"
                >
                  <span class="btn-text">搜索</span>
                  <span class="btn-icon">→</span>
                </button>
              </div>
            </div>
          </div>

          <!-- 用户信息卡片 -->
          <transition name="user-card">
            <div v-if="queriedUser" class="user-card">
              <div class="user-avatar">
                <img 
                  v-if="avatarFullUrl" 
                  :src="avatarFullUrl" 
                  :alt="queriedUser.nickname || queriedUser.username"
                  class="avatar-image"
                />
                <div v-else class="avatar-placeholder">
                  <span class="avatar-icon">👤</span>
                </div>
                <div class="avatar-border"></div>
              </div>
              
              <div class="user-details">
                <div class="user-main-info">
                  <h4 class="user-name">{{ queriedUser.nickname || queriedUser.username }}</h4>
                  <span class="user-id">ID: {{ queriedUser.id }}</span>
                </div>
                
                <div class="user-meta">
                  <div v-if="queriedUser.nickname" class="meta-item">
                    <span class="meta-label">用户名:</span>
                    <span class="meta-value">{{ queriedUser.username }}</span>
                  </div>
                  <div v-if="queriedUser.personalMessage" class="meta-item">
                    <span class="meta-label">个性签名:</span>
                    <span class="meta-value">{{ queriedUser.personalMessage }}</span>
                  </div>
                </div>
                
                <div class="user-actions">
                  <button class="profile-btn" @click="viewProfile" title="查看主页">
                    <span class="btn-icon">👁️</span>
                    <span class="btn-text">查看主页</span>
                  </button>
                </div>
              </div>
            </div>
          </transition>
        </div>

        <!-- 对话框底部 -->
        <div class="dialog-footer">
          <button 
            class="cancel-btn" 
            @click="$emit('close')"
          >
            <span class="btn-icon">❌</span>
            <span class="btn-text">取消</span>
          </button>
          
          <button 
            class="confirm-btn" 
            @click="sendRequest" 
            :disabled="!queriedUser"
          >
            <span class="btn-icon">✨</span>
            <span class="btn-text">发送请求</span>
          </button>
        </div>
      </div>
    </div>
  </transition>
</template>

<script setup>
import { ref, computed } from 'vue';
import { getUserInfo, addFriendRequest } from '@/services/user';
import { useRouter } from 'vue-router';

const props = defineProps({ visible: Boolean });
const emit  = defineEmits(['close', 'view-profile']);
const router = useRouter();

const inputId = ref('');
const queriedUser = ref(null);

const baseURL = import.meta.env.VITE_API_BASE;
const avatarFullUrl = computed(() =>
  queriedUser.value && queriedUser.value.avatar
    ? baseURL + queriedUser.value.avatar
    : ''
);

async function queryUser() {
  if (!inputId.value) return alert('请输入用户ID');
  try {
    const res = await getUserInfo(inputId.value);
    if (res.data.status === 'success') {
      queriedUser.value = res.data.user;
    } else {
      alert(res.data.msg || '未找到该用户');
      queriedUser.value = null;
    }
  } catch (e) {
    console.error(e);
    alert('查询失败，请稍后重试');
  }
}

function viewProfile() {
  emit('close');
  // 使用命名路由，传递用户 ID
  //router.push({ name: 'Profile', params: { id: queriedUser.value.id } });
  router.push({ name: 'Profile', query: { id: String(queriedUser.value.id) } });

}

async function sendRequest() {
  const fromId = localStorage.getItem('userId');
  const toId   = queriedUser.value.id;
  try {
    const res = await addFriendRequest(fromId, toId);
    if (res.data.status === 'success') {
      alert(res.data.message || '好友申请已发送');
      emit('close');
    } else {
      alert(res.data.message || '发送失败');
    }
  } catch (e) {
    console.error('发送好友申请失败', e);
    alert('发送失败，好友申请尚未通过或网络连接超时');
  }
}

// 处理遮罩层点击
function handleOverlayClick() {
  emit('close');
}
</script>

<style scoped>
/* 现代化对话框样式 */
.dialog-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.6);
  backdrop-filter: blur(8px);
  display: flex;
  justify-content: center;
  align-items: center;
  z-index: 9999;
  padding: var(--space-4);
}

.modern-dialog {
  background: var(--bg-primary);
  border-radius: var(--radius-xl);
  box-shadow: var(--shadow-xl);
  width: 100%;
  max-width: 500px;
  max-height: 90vh;
  overflow: hidden;
  position: relative;
  animation: dialogSlideIn 0.4s ease-out;
}

/* 对话框头部 */
.dialog-header {
  background: var(--primary-gradient);
  color: var(--text-white);
  padding: var(--space-6);
  position: relative;
  overflow: hidden;
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.dialog-header::before {
  content: '';
  position: absolute;
  top: -50%;
  left: -50%;
  width: 200%;
  height: 200%;
  background: radial-gradient(circle, rgba(255,255,255,0.1) 0%, transparent 70%);
  animation: headerFloat 8s ease-in-out infinite;
}

.header-content {
  display: flex;
  align-items: center;
  gap: var(--space-4);
  position: relative;
  z-index: 2;
}

.header-icon {
  font-size: 2.5rem;
  animation: pulse 2s infinite;
}

.header-text {
  flex: 1;
}

.dialog-title {
  margin: 0 0 var(--space-1);
  font-size: 1.5rem;
  font-weight: 700;
  text-shadow: 0 1px 2px rgba(0, 0, 0, 0.1);
}

.dialog-subtitle {
  margin: 0;
  opacity: 0.9;
  font-size: 0.9rem;
  font-weight: 400;
}

.close-btn {
  background: rgba(255, 255, 255, 0.2);
  border: none;
  border-radius: 50%;
  width: 40px;
  height: 40px;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: all var(--transition-normal);
  color: var(--text-white);
  position: relative;
  z-index: 2;
}

.close-btn:hover {
  background: rgba(255, 255, 255, 0.3);
  transform: rotate(90deg) scale(1.1);
}

.close-icon {
  font-size: 1.2rem;
  font-weight: bold;
}

/* 对话框主体 */
.dialog-body {
  padding: var(--space-6);
}

/* 搜索区域 */
.search-section {
  margin-bottom: var(--space-6);
}

.search-field {
  position: relative;
}

.input-wrapper {
  display: flex;
  align-items: center;
  background: var(--bg-secondary);
  border-radius: var(--radius-lg);
  padding: var(--space-1);
  transition: all var(--transition-normal);
  border: 2px solid transparent;
}

.input-wrapper:focus-within {
  border-color: var(--primary-color);
  box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
  background: var(--bg-primary);
}

.input-icon {
  color: var(--text-light);
  font-size: 1.2rem;
  margin: 0 var(--space-3);
  transition: color var(--transition-fast);
}

.input-wrapper:focus-within .input-icon {
  color: var(--primary-color);
}

.search-input {
  flex: 1;
  border: none;
  outline: none;
  background: transparent;
  padding: var(--space-3) var(--space-2);
  font-size: 1rem;
  color: var(--text-primary);
}

.search-input::placeholder {
  color: var(--text-light);
}

.search-btn {
  background: var(--primary-gradient);
  color: var(--text-white);
  border: none;
  border-radius: var(--radius-lg);
  padding: var(--space-3) var(--space-4);
  cursor: pointer;
  transition: all var(--transition-normal);
  display: flex;
  align-items: center;
  gap: var(--space-2);
  font-weight: 600;
  white-space: nowrap;
}

.search-btn:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: var(--shadow-lg);
}

.search-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

/* 用户信息卡片 */
.user-card {
  background: linear-gradient(135deg, #f8fafc, #e2e8f0);
  border-radius: var(--radius-lg);
  padding: var(--space-6);
  display: flex;
  gap: var(--space-4);
  align-items: flex-start;
  border: 1px solid var(--bg-tertiary);
  position: relative;
  overflow: hidden;
}

.user-card::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  height: 3px;
  background: var(--primary-gradient);
}

/* 用户头像 */
.user-avatar {
  position: relative;
  flex-shrink: 0;
}

.avatar-image,
.avatar-placeholder {
  width: 80px;
  height: 80px;
  border-radius: 50%;
  object-fit: cover;
  border: 3px solid var(--bg-primary);
  box-shadow: var(--shadow-md);
}

.avatar-placeholder {
  background: var(--primary-gradient);
  display: flex;
  align-items: center;
  justify-content: center;
  color: var(--text-white);
  font-size: 2rem;
}

.avatar-border {
  position: absolute;
  top: -3px;
  left: -3px;
  right: -3px;
  bottom: -3px;
  border-radius: 50%;
  background: var(--primary-gradient);
  z-index: -1;
  opacity: 0.3;
}

/* 用户详情 */
.user-details {
  flex: 1;
  min-width: 0;
}

.user-main-info {
  margin-bottom: var(--space-3);
}

.user-name {
  margin: 0 0 var(--space-1);
  font-size: 1.3rem;
  font-weight: 700;
  color: var(--text-primary);
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.user-id {
  background: var(--primary-color);
  color: var(--text-white);
  font-size: 0.75rem;
  font-weight: 600;
  padding: var(--space-1) var(--space-2);
  border-radius: var(--radius-full);
  display: inline-block;
}

.user-meta {
  margin-bottom: var(--space-4);
}

.meta-item {
  display: flex;
  gap: var(--space-2);
  margin-bottom: var(--space-2);
  align-items: center;
}

.meta-label {
  font-weight: 600;
  color: var(--text-secondary);
  font-size: 0.9rem;
  min-width: 70px;
}

.meta-value {
  color: var(--text-primary);
  font-size: 0.9rem;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  flex: 1;
}

.user-actions {
  display: flex;
  gap: var(--space-2);
}

.profile-btn {
  background: var(--bg-primary);
  color: var(--primary-color);
  border: 2px solid var(--primary-color);
  border-radius: var(--radius-lg);
  padding: var(--space-2) var(--space-3);
  cursor: pointer;
  transition: all var(--transition-normal);
  display: flex;
  align-items: center;
  gap: var(--space-2);
  font-weight: 600;
  font-size: 0.9rem;
}

.profile-btn:hover {
  background: var(--primary-color);
  color: var(--text-white);
  transform: translateY(-1px);
}

/* 对话框底部 */
.dialog-footer {
  padding: var(--space-6);
  background: var(--bg-secondary);
  display: flex;
  gap: var(--space-3);
  justify-content: flex-end;
  border-top: 1px solid var(--bg-tertiary);
}

.cancel-btn,
.confirm-btn {
  padding: var(--space-3) var(--space-6);
  border-radius: var(--radius-lg);
  border: none;
  cursor: pointer;
  transition: all var(--transition-normal);
  display: flex;
  align-items: center;
  gap: var(--space-2);
  font-weight: 600;
  font-size: 0.95rem;
}

.cancel-btn {
  background: var(--bg-primary);
  color: var(--text-secondary);
  border: 2px solid var(--bg-tertiary);
}

.cancel-btn:hover {
  background: var(--bg-tertiary);
  color: var(--text-primary);
  transform: translateY(-1px);
}

.confirm-btn {
  background: var(--primary-gradient);
  color: var(--text-white);
  min-width: 140px;
  justify-content: center;
}

.confirm-btn:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: var(--shadow-lg);
}

.confirm-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

/* 动画 */
.dialog-fade-enter-active,
.dialog-fade-leave-active {
  transition: all var(--transition-normal);
}

.dialog-fade-enter-from {
  opacity: 0;
}

.dialog-fade-leave-to {
  opacity: 0;
}

.dialog-fade-enter-from .modern-dialog {
  transform: scale(0.9) translateY(20px);
}

.dialog-fade-leave-to .modern-dialog {
  transform: scale(0.9) translateY(-20px);
}

.user-card-enter-active,
.user-card-leave-active {
  transition: all var(--transition-normal);
}

.user-card-enter-from {
  opacity: 0;
  transform: translateY(20px) scale(0.95);
}

.user-card-leave-to {
  opacity: 0;
  transform: translateY(-20px) scale(0.95);
}

@keyframes dialogSlideIn {
  from {
    transform: scale(0.9) translateY(30px);
    opacity: 0;
  }
  to {
    transform: scale(1) translateY(0);
    opacity: 1;
  }
}

@keyframes headerFloat {
  0%, 100% {
    transform: translateX(-10px) translateY(-5px) rotate(0deg);
  }
  50% {
    transform: translateX(10px) translateY(5px) rotate(2deg);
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
  .dialog-overlay {
    padding: var(--space-2);
  }
  
  .modern-dialog {
    max-width: none;
  }
  
  .dialog-header,
  .dialog-body,
  .dialog-footer {
    padding: var(--space-4);
  }
  
  .user-card {
    flex-direction: column;
    text-align: center;
    gap: var(--space-3);
  }
  
  .avatar-image,
  .avatar-placeholder {
    width: 60px;
    height: 60px;
  }
  
  .header-icon {
    font-size: 2rem;
  }
  
  .dialog-title {
    font-size: 1.3rem;
  }
}

@media (max-width: 480px) {
  .dialog-header,
  .dialog-body,
  .dialog-footer {
    padding: var(--space-3);
  }
  
  .dialog-footer {
    flex-direction: column;
  }
  
  .cancel-btn,
  .confirm-btn {
    width: 100%;
    justify-content: center;
  }
  
  .input-wrapper {
    flex-direction: column;
    gap: var(--space-2);
  }
  
  .search-btn {
    width: 100%;
    justify-content: center;
  }
}
</style>
