<template>
  <div class="online-status-test">
    <h2>在线状态同步测试</h2>
    
    <div class="status-info">
      <p>当前用户ID: {{ currentUserId }}</p>
      <p>WebSocket状态: {{ wsStatus }}</p>
      <p>好友总数: {{ friendCount }}</p>
      <p>连接状态: {{ heartbeatStats.isConnected ? '已连接' : '未连接' }}</p>
      <p>心跳统计: 发送 {{ heartbeatStats.sent }} 次，接收 {{ heartbeatStats.received }} 次</p>
      <p>最后发送: {{ heartbeatStats.lastSent || '无' }}</p>
      <p>最后接收: {{ heartbeatStats.lastReceived || '无' }}</p>
    </div>

    <div class="friends-list">
      <h3>好友在线状态</h3>
      <div v-if="friends.length === 0" class="no-friends">
        暂无好友或正在加载中...
      </div>
      <div v-else>
        <div 
          v-for="friend in friends" 
          :key="friend.id" 
          class="friend-item"
          :class="{ online: friend.is_online }"
        >
          <div class="friend-info">
            <span class="friend-name">{{ friend.nickname || friend.username }}</span>
            <span class="friend-id">(ID: {{ friend.id }})</span>
          </div>
          <div class="status-indicator" :class="{ online: friend.is_online }">
            {{ friend.is_online ? '在线' : '离线' }}
          </div>
        </div>
      </div>
    </div>

    <div class="actions">
      <button @click="refreshStatus" :disabled="refreshing">
        {{ refreshing ? '刷新中...' : '刷新状态' }}
      </button>
      <button @click="goToChat">返回聊天页面</button>
      <button @click="goToVideoCall">进入视频通话页面</button>
    </div>
  </div>
</template>

<script>
import { useOnlineStatus } from '@/composables/useOnlineStatus';

export default {
  name: 'OnlineStatusTest',
  data() {
    return {
      currentUserId: null,
      wsStatus: '未连接',
      refreshing: false,
      statusCleanup: null,
    };
  },
  setup() {
    const { 
      initOnlineWS, 
      addStatusListener, 
      friends,
      refreshOnlineStatus,
      heartbeatStats
    } = useOnlineStatus();
    
    return {
      initOnlineWS,
      addStatusListener,
      friends,
      refreshOnlineStatus,
      heartbeatStats
    };
  },
  computed: {
    friendCount() {
      return this.friends.length;
    }
  },
  mounted() {
    this.currentUserId = localStorage.getItem('userId');
    
    if (!this.currentUserId) {
      alert('未检测到登录信息，请先登录！');
      this.$router.push('/login');
      return;
    }

    // 初始化在线状态连接
    this.initOnlineWS();
    
    // 设置状态监听器
    this.statusCleanup = this.addStatusListener((type, data) => {
      console.log('收到状态更新:', type, data);
      
      if (type === 'batch_update') {
        this.wsStatus = '已连接 - 批量更新';
      } else if (type === 'single_update') {
        this.wsStatus = '已连接 - 单个更新';
      }
    });
    
    this.wsStatus = '连接中...';
  },
  beforeUnmount() {
    if (this.statusCleanup) {
      this.statusCleanup();
    }
  },
  methods: {
    async refreshStatus() {
      this.refreshing = true;
      try {
        this.refreshOnlineStatus();
        setTimeout(() => {
          this.refreshing = false;
        }, 1000);
      } catch (err) {
        console.error('刷新状态失败:', err);
        this.refreshing = false;
      }
    },
    
    goToChat() {
      this.$router.push('/communication');
    },
    
    goToVideoCall() {
      this.$router.push('/video-call');
    }
  }
};
</script>

<style scoped>
.online-status-test {
  max-width: 800px;
  margin: 20px auto;
  padding: 20px;
  background: #fff;
  border-radius: 12px;
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.1);
}

.status-info {
  background: #f8f9fa;
  padding: 15px;
  border-radius: 8px;
  margin-bottom: 20px;
}

.status-info p {
  margin: 5px 0;
  font-weight: 600;
}

.friends-list {
  margin-bottom: 20px;
}

.no-friends {
  text-align: center;
  color: #666;
  padding: 20px;
  background: #f8f9fa;
  border-radius: 8px;
}

.friend-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px;
  margin-bottom: 8px;
  border: 1px solid #ddd;
  border-radius: 8px;
  transition: all 0.3s ease;
}

.friend-item.online {
  background: #e8f5e8;
  border-color: #28a745;
}

.friend-info {
  flex: 1;
}

.friend-name {
  font-weight: 600;
  margin-right: 8px;
}

.friend-id {
  color: #666;
  font-size: 0.9em;
}

.status-indicator {
  padding: 4px 12px;
  border-radius: 20px;
  font-size: 0.9em;
  font-weight: 600;
  background: #dc3545;
  color: white;
}

.status-indicator.online {
  background: #28a745;
}

.actions {
  display: flex;
  gap: 12px;
  flex-wrap: wrap;
}

.actions button {
  padding: 10px 20px;
  border: none;
  border-radius: 6px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
}

.actions button:first-child {
  background: #007bff;
  color: white;
}

.actions button:first-child:hover:not(:disabled) {
  background: #0056b3;
}

.actions button:first-child:disabled {
  background: #6c757d;
  cursor: not-allowed;
}

.actions button:nth-child(2) {
  background: #28a745;
  color: white;
}

.actions button:nth-child(2):hover {
  background: #1e7e34;
}

.actions button:last-child {
  background: #ffc107;
  color: #212529;
}

.actions button:last-child:hover {
  background: #e0a800;
}

@media (max-width: 600px) {
  .actions {
    flex-direction: column;
  }
  
  .actions button {
    width: 100%;
  }
  
  .friend-item {
    flex-direction: column;
    align-items: flex-start;
    gap: 8px;
  }
  
  .status-indicator {
    align-self: flex-end;
  }
}
</style>