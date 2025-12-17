<template>
  <div class="login-container">
    <!-- 背景装饰 -->
    <div class="bg-decoration">
      <div class="circle circle-1"></div>
      <div class="circle circle-2"></div>
      <div class="circle circle-3"></div>
      <div class="floating-shapes">
        <div class="shape shape-1"></div>
        <div class="shape shape-2"></div>
        <div class="shape shape-3"></div>
      </div>
    </div>

    <div class="login-card">
      <!-- Logo区域 -->
      <div class="logo-section">
        <div class="logo-icon"></div>
        <h1 class="app-title">汕聊</h1>
        <p class="app-subtitle">连接你我，畅享沟通</p>
      </div>

      <!-- 切换按钮 -->
      <div class="mode-switcher">
        <button 
          @click="mode = 'login'"
          :class="{ active: mode === 'login' }"
          class="mode-btn"
        >
          <span class="btn-icon"></span>
          登录
        </button>
        <button 
          @click="mode = 'register'"
          :class="{ active: mode === 'register' }"
          class="mode-btn"
        >
          <span class="btn-icon"></span>
          注册
        </button>
        <div class="mode-indicator" :class="{ 'register-active': mode === 'register' }"></div>
      </div>

      <!-- 表单容器 -->
      <div class="form-container">
        <!-- 登录表单 -->
        <transition name="slide-fade">
          <form v-if="mode === 'login'" @submit.prevent="handleLogin" class="auth-form">
            <!-- 错误提示 -->
            <transition name="error-fade">
              <div v-if="loginErrorMessage" class="error-alert">
                <span class="error-icon"></span>
                {{ loginErrorMessage }}
              </div>
            </transition>

            <div class="welcome-text">
              <h2>欢迎回来！</h2>
              <p>继续您的聊天之旅</p>
            </div>

            <div class="form-fields">
              <div class="field-group">
                <div class="input-wrapper">
                  <span class="input-icon"></span>
                  <input
                    id="login-username"
                    v-model="loginData.username"
                    type="text"
                    placeholder="请输入用户名"
                    required
                    class="form-input"
                  />
                </div>
              </div>

              <div class="field-group">
                <div class="input-wrapper">
                  <span class="input-icon"></span>
                  <input
                    id="login-password"
                    v-model="loginData.password"
                    type="password"
                    placeholder="请输入密码"
                    required
                    class="form-input"
                  />
                </div>
              </div>
            </div>

            <button type="submit" class="submit-btn login-btn">
              <span class="btn-text">立即登录</span>
              <span class="btn-arrow"></span>
            </button>
          </form>
        </transition>

        <!-- 注册表单 -->
        <transition name="slide-fade">
          <form v-if="mode === 'register'" @submit.prevent="handleRegister" class="auth-form">
            <!-- 错误提示 -->
            <transition name="error-fade">
              <div v-if="registerErrorMessage" class="error-alert">
                <span class="error-icon"></span>
                {{ registerErrorMessage }}
              </div>
            </transition>

            <div class="welcome-text">
              <h2>创建账号</h2>
              <p>开启全新的聊天体验</p>
            </div>

            <div class="form-fields">
              <div class="field-group">
                <div class="input-wrapper">
                  <span class="input-icon"></span>
                  <input
                    id="reg-username"
                    v-model="registerData.username"
                    type="text"
                    placeholder="请输入用户名"
                    required
                    class="form-input"
                  />
                </div>
              </div>

              <div class="field-group">
                <div class="input-wrapper">
                  <span class="input-icon"></span>
                  <input
                    id="reg-password"
                    v-model="registerData.password"
                    type="password"
                    placeholder="请输入密码"
                    required
                    class="form-input"
                  />
                </div>
              </div>

              <div class="field-group">
                <div class="input-wrapper">
                  <span class="input-icon"></span>
                  <input
                    id="reg-email"
                    v-model="registerData.email"
                    type="email"
                    placeholder="请输入邮箱地址"
                    required
                    class="form-input"
                  />
                </div>
              </div>

              <div class="field-group verification-group">
                <div class="input-wrapper code-wrapper">
                  <span class="input-icon"></span>
                  <input
                    id="reg-code"
                    v-model="registerData.code"
                    type="text"
                    placeholder="请输入验证码"
                    required
                    class="form-input code-input"
                  />
                </div>
                <button 
                  type="button" 
                  @click="sendCode" 
                  :disabled="countdown > 0"
                  class="code-btn"
                >
                  <span v-if="countdown > 0" class="countdown-text">
                    {{ countdown }}s
                  </span>
                  <span v-else>发送验证码</span>
                </button>
              </div>
            </div>

            <button type="submit" class="submit-btn register-btn">
              <span class="btn-text">立即注册</span>
              <span class="btn-arrow"></span>
            </button>
          </form>
        </transition>
      </div>
    </div>
  </div>
</template>

<script>
import { ref } from 'vue';
import { useRouter } from 'vue-router';
import { login, register, sendEmailCode } from '@/services/auth';

export default {
  name: 'LoginRegister',
  setup() {
    const router = useRouter();
    const mode = ref('login');
    const loginErrorMessage = ref('');
    const registerErrorMessage = ref('');
    const loginData = ref({ username: '', password: '' });
    const registerData = ref({ username: '', password: '', email: '', code: '' });

    const countdown = ref(0);

    const sendCode = async () => {
      if (!registerData.value.email) {
        registerErrorMessage.value = '请输入邮箱';
        return;
      }
      try {
        const { data } = await sendEmailCode({ email: registerData.value.email });
        registerErrorMessage.value = data.msg || '验证码已发送';
        countdown.value = 60;
        const timer = setInterval(() => {
          countdown.value--;
          if (countdown.value <= 0) clearInterval(timer);
        }, 1000);
      } catch (err) {
        registerErrorMessage.value = err.response?.data?.msg || '验证码发送失败';
      }
    };

    const handleLogin = async () => {
      try {
        const { data } = await login(loginData.value);
        loginErrorMessage.value = '';
        localStorage.setItem('userId', data.user_id);
        localStorage.setItem('username', data.username);
        router.push('/comm');
      } catch (err) {
        loginErrorMessage.value = err.response?.data?.message || '登录失败，请重试';
      }
    };

    const handleRegister = async () => {
      if (!registerData.value.code) {
        registerErrorMessage.value = '请输入验证码';
        return;
      }
      try {
        const { data } = await register(registerData.value);
        if (data.status === 'fail') {
          registerErrorMessage.value = data.msg || '注册失败';
          return;
        }
        registerErrorMessage.value = '';
        alert('注册成功，请登录'); // ✅ 注册成功提示
        mode.value = 'login';
      } catch (err) {
        registerErrorMessage.value = err.response?.data?.msg || '注册失败，请重试';
      }
    };


    return {
      mode,
      loginData,
      registerData,
      loginErrorMessage,
      registerErrorMessage,
      handleLogin,
      handleRegister,
      sendCode,
      countdown
    };
  }
};
</script>


<style scoped>
/* 登录注册页面样式 */
.login-container {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  position: relative;
  overflow: hidden;
  background: var(--bg-gradient);
}

/* 背景装饰 */
.bg-decoration {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  pointer-events: none;
  overflow: hidden;
}

.circle {
  position: absolute;
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.1);
  backdrop-filter: blur(10px);
  animation: float 6s ease-in-out infinite;
}

.circle-1 {
  width: 200px;
  height: 200px;
  top: 10%;
  left: 10%;
  animation-delay: 0s;
}

.circle-2 {
  width: 150px;
  height: 150px;
  top: 60%;
  right: 15%;
  animation-delay: 2s;
}

.circle-3 {
  width: 100px;
  height: 100px;
  bottom: 20%;
  left: 20%;
  animation-delay: 4s;
}

.floating-shapes {
  position: absolute;
  width: 100%;
  height: 100%;
}

.shape {
  position: absolute;
  background: linear-gradient(45deg, rgba(255, 255, 255, 0.1), rgba(255, 255, 255, 0.05));
  animation: rotate 20s linear infinite;
}

.shape-1 {
  width: 80px;
  height: 80px;
  top: 20%;
  right: 10%;
  clip-path: polygon(50% 0%, 0% 100%, 100% 100%);
}

.shape-2 {
  width: 60px;
  height: 60px;
  bottom: 30%;
  left: 10%;
  clip-path: polygon(25% 0%, 100% 0%, 75% 100%, 0% 100%);
  animation-delay: 5s;
}

.shape-3 {
  width: 40px;
  height: 40px;
  top: 40%;
  left: 5%;
  border-radius: 50%;
  animation-delay: 10s;
}

/* 登录卡片 */
.login-card {
  background: rgba(255, 255, 255, 0.95);
  backdrop-filter: blur(20px);
  border-radius: var(--radius-xl);
  box-shadow: var(--shadow-xl);
  padding: var(--space-8);
  width: 100%;
  max-width: 450px;
  margin: var(--space-4);
  position: relative;
  z-index: 1;
  animation: fadeInUp 0.6s ease-out;
}

/* Logo区域 */
.logo-section {
  text-align: center;
  margin-bottom: var(--space-6);
}

.logo-icon {
  font-size: 3rem;
  margin-bottom: var(--space-3);
  animation: pulse 2s infinite;
  display: none;
}

.app-title {
  font-size: 2rem;
  font-weight: 700;
  margin: 0 0 var(--space-2);
  background: var(--primary-gradient);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.app-subtitle {
  color: var(--text-secondary);
  margin: 0;
  font-size: 0.9rem;
}

/* 模式切换器 */
.mode-switcher {
  position: relative;
  display: flex;
  background: var(--bg-secondary);
  border-radius: var(--radius-full);
  padding: var(--space-1);
  margin-bottom: var(--space-8);
}

.mode-btn {
  flex: 1;
  background: transparent;
  border: none;
  padding: var(--space-3) var(--space-4);
  border-radius: var(--radius-full);
  font-weight: 600;
  cursor: pointer;
  transition: all var(--transition-normal);
  position: relative;
  z-index: 2;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: var(--space-2);
}

.mode-btn.active {
  color: var(--text-white);
}

.btn-icon {
  font-size: 1rem;
  display: none;
}

.mode-indicator {
  position: absolute;
  top: var(--space-1);
  left: var(--space-1);
  width: calc(50% - var(--space-1));
  height: calc(100% - calc(var(--space-1) * 2));
  background: var(--primary-gradient);
  border-radius: var(--radius-full);
  transition: transform var(--transition-normal);
  box-shadow: var(--shadow-md);
}

.mode-indicator.register-active {
  transform: translateX(100%);
}

/* 表单容器 */
.form-container {
  position: relative;
  overflow: hidden;
}

.auth-form {
  width: 100%;
}

.welcome-text {
  text-align: center;
  margin-bottom: var(--space-6);
}

.welcome-text h2 {
  font-size: 1.5rem;
  font-weight: 700;
  color: var(--text-primary);
  margin: 0 0 var(--space-2);
}

.welcome-text p {
  color: var(--text-secondary);
  margin: 0;
  font-size: 0.9rem;
}

/* 表单字段 */
.form-fields {
  margin-bottom: var(--space-6);
}

.field-group {
  margin-bottom: var(--space-6);
}

.input-wrapper {
  position: relative;
  display: flex;
  align-items: center;
}

.input-icon {
  position: absolute;
  left: var(--space-4);
  color: var(--text-light);
  font-size: 1.1rem;
  z-index: 2;
  transition: color var(--transition-fast);
  display: none;
}

.form-input {
  width: 100%;
  padding: var(--space-4);
  border: 2px solid var(--bg-tertiary);
  border-radius: var(--radius-lg);
  font-size: 1rem;
  background: var(--bg-primary);
  transition: all var(--transition-normal);
  outline: none;
}

.form-input:focus {
  border-color: var(--primary-color);
  box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
}

.form-input:focus ~ .input-icon {
  color: var(--primary-color);
}

/* 验证码组 */
.verification-group {
  display: flex;
  gap: var(--space-3);
  align-items: flex-end;
}

.code-wrapper {
  flex: 1;
}

.code-input {
  padding-right: var(--space-4) !important;
}

.code-btn {
  background: var(--secondary-gradient);
  color: var(--text-white);
  border: none;
  padding: var(--space-4) var(--space-6);
  border-radius: var(--radius-lg);
  font-weight: 600;
  cursor: pointer;
  transition: all var(--transition-normal);
  white-space: nowrap;
  min-width: 120px;
  height: 3.2rem;
}

.code-btn:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: var(--shadow-lg);
}

.code-btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
  transform: none;
}

.countdown-text {
  font-variant-numeric: tabular-nums;
}

/* 提交按钮 */
.submit-btn {
  width: 100%;
  padding: var(--space-4);
  border: none;
  border-radius: var(--radius-lg);
  font-size: 1.1rem;
  font-weight: 600;
  cursor: pointer;
  transition: all var(--transition-normal);
  display: flex;
  align-items: center;
  justify-content: center;
  gap: var(--space-3);
  position: relative;
  overflow: hidden;
}

.login-btn {
  background: var(--primary-gradient);
  color: var(--text-white);
}

.register-btn {
  background: var(--secondary-gradient);
  color: var(--text-white);
}

.submit-btn:hover {
  transform: translateY(-2px);
  box-shadow: var(--shadow-xl);
}

.submit-btn:active {
  transform: translateY(0);
}

.btn-text {
  font-size: 1rem;
}

.btn-arrow {
  font-size: 1.2rem;
  transition: transform var(--transition-fast);
  display: none;
}

.submit-btn:hover .btn-arrow {
  transform: translateX(4px);
}

/* 错误提示 */
.error-alert {
  background: linear-gradient(135deg, #fee2e2, #fecaca);
  color: var(--error-color);
  padding: var(--space-3) var(--space-4);
  border-radius: var(--radius-lg);
  margin-bottom: var(--space-4);
  display: flex;
  align-items: center;
  gap: var(--space-2);
  border-left: 4px solid var(--error-color);
  animation: shake 0.5s ease-in-out;
}

.error-icon {
  font-size: 1.1rem;
  display: none;
}

/* 动画 */
@keyframes float {
  0%, 100% {
    transform: translateY(0) rotate(0deg);
  }
  50% {
    transform: translateY(-20px) rotate(180deg);
  }
}

@keyframes rotate {
  from {
    transform: rotate(0deg);
  }
  to {
    transform: rotate(360deg);
  }
}

@keyframes fadeInUp {
  from {
    opacity: 0;
    transform: translateY(30px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

@keyframes shake {
  0%, 100% {
    transform: translateX(0);
  }
  25% {
    transform: translateX(-5px);
  }
  75% {
    transform: translateX(5px);
  }
}

/* 过渡动画 */
.slide-fade-enter-active,
.slide-fade-leave-active {
  transition: all var(--transition-normal);
}

.slide-fade-enter-from {
  opacity: 0;
  transform: translateX(30px);
}

.slide-fade-leave-to {
  opacity: 0;
  transform: translateX(-30px);
}

.error-fade-enter-active,
.error-fade-leave-active {
  transition: all var(--transition-normal);
}

.error-fade-enter-from,
.error-fade-leave-to {
  opacity: 0;
  transform: translateY(-10px);
}

/* 响应式设计 */
@media (max-width: 768px) {
  .login-card {
    margin: var(--space-2);
    padding: var(--space-6);
    max-width: none;
  }
  
  .circle {
    display: none;
  }
  
  .verification-group {
    flex-direction: column;
    gap: var(--space-4);
  }
  
  .code-btn {
    width: 100%;
    min-width: auto;
  }
  
  .app-title {
    font-size: 1.75rem;
  }
  
  .welcome-text h2 {
    font-size: 1.25rem;
  }
}

@media (max-width: 480px) {
  .login-card {
    margin: var(--space-1);
    padding: var(--space-4);
    border-radius: var(--radius-lg);
  }
  
  .form-input {
    padding: var(--space-3) var(--space-3) var(--space-3) 2.5rem;
  }
  
  .input-icon {
    left: var(--space-3);
  }
  
  .floating-label {
    left: 2.5rem;
  }
}
</style>
