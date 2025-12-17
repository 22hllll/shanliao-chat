<template>
  <div class="comm-container">
    <!-- 桌面端侧边栏 -->
    <aside class="sidebar desktop-only">
      <div 
        class="nav-item" 
        :class="{ active: mode==='chat'}" 
        @click="mode = 'chat'">
        聊天
      </div>
      <div 
        class="nav-item" 
        :class="{ active: mode==='video'}" 
        @click="mode = 'video'">
        视频通话
      </div>
      <div 
        class="nav-item" 
        :class="{ active: mode==='profile'}" 
        @click="mode = 'profile'">
        个人主页
      </div>
    </aside>

    <!-- 主界面 -->
    <main class="main-view">
      <ChatWindow v-if="mode==='chat'" />
      <VideoCall v-else-if="mode==='video'" />
      <ProfileView v-else />
    </main>

    <!-- 手机端底部导航 -->
    <nav class="mobile-nav mobile-only">
      <div 
        class="nav-item" 
        :class="{ active: mode==='chat'}" 
        @click="mode = 'chat'">
        聊天
      </div>
      <div 
        class="nav-item" 
        :class="{ active: mode==='video'}" 
        @click="mode = 'video'">
        视频
      </div>
      <div 
        class="nav-item" 
        :class="{ active: mode==='profile'}" 
        @click="mode = 'profile'">
        我的
      </div>
    </nav>
  </div>
</template>

<script>
import { ref } from 'vue';
import ChatWindow from '@/components/ChatWindow.vue';
import ProfileView from '@/views/ProfileView.vue';
import VideoCall from '@/views/VideoCall.vue';

export default {
  name: 'CommunicationView',
  setup() {
    const mode = ref('chat');
    return { mode };
  },
  components: { ChatWindow, ProfileView, VideoCall }
};
</script>

<style scoped>
.comm-container {
  display: flex;
  height: 100vh;
  flex-direction: row;
}

/* 桌面端侧边栏 */
.sidebar {
  width: 200px;
  background: #2d3a4b;
  color: #fff;
  display: flex;
  flex-direction: column;
}
.nav-item {
  padding: 1rem;
  cursor: pointer;
  text-align: center;
  transition: background 0.3s;
}
.nav-item:hover {
  background: #1e2733;
}
.nav-item.active {
  background: #1b2430;
  font-weight: bold;
}

/* 主界面 */
.main-view {
  flex: 1;
  background: #f5f5f5;
  padding: 1rem;
  overflow-y: auto;
}

/* 手机端底部导航 */
.mobile-nav {
  position: fixed;
  bottom: 0;
  left: 0;
  right: 0;
  height: 56px;
  background: #2d3a4b;
  display: flex;
  justify-content: space-around;
  align-items: center;
  color: #fff;
}
.mobile-nav .nav-item {
  flex: 1;
  text-align: center;
  padding: 0.5rem 0;
}
.mobile-nav .nav-item.active {
  background: #1b2430;
  font-weight: bold;
}

/* 响应式 */
.desktop-only { display: flex; }
.mobile-only { display: none; }

@media (max-width: 768px) {
  .comm-container {
    flex-direction: column;
  }
  .desktop-only { display: none; }
  .mobile-only { display: flex; }
  .main-view {
    flex: 1;
    padding-bottom: 56px; /* 预留底部导航高度 */
  }
}
</style>
