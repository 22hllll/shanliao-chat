<template>
  <div class="chat-app">
    <h2>汕聊WebRTC 视频/语音通话</h2>

    <!-- 用户信息 -->
    <div class="user-info">
      <span>当前用户 ID：{{ userId }}</span>
      <span class="call-status">通话状态：{{ callStatus }}</span>
    </div>

    <!-- 铃声音频标签 -->
    <audio ref="ringtone" src="/ringtone.mp3" preload="auto"></audio>

    <!-- 好友列表 -->
    <div class="friends-section">
      <h3>好友列表</h3>
      <div class="friend-list">
        <div v-if="friends.length === 0">好友列表为空或加载中...</div>
        <div
          v-for="friend in friends"
          :key="friend.id"
          :class="['friend-item', { selected: peerId === friend.id }]"
          @click="selectFriend(friend)"
        >
          <span :class="['status-indicator', friend.is_online ? 'online' : 'offline']"></span>
          {{ friend.nickname || friend.username }} (ID: {{ friend.id }})
          <span v-if="friend.is_online" class="online-text">[在线]</span>
          <span v-else class="offline-text">[离线]</span>
        </div>
      </div>
    </div>

    <!-- 通话类型选择 -->
    <div class="call-settings">
      <label>通话类型：</label>
      <label><input type="radio" value="video" v-model="callType" /> 视频通话</label>
      <label><input type="radio" value="audio" v-model="callType" /> 语音通话</label>
    </div>

    <!-- 通话控制区 -->
    <div class="call-controls">
      <span>通话对象：{{ selectedFriendText }}</span>
      <button class="btn primary" @click="startCall">发起通话</button>
      <button class="btn danger" @click="hangUp">挂断</button>
      <button v-if="isCalling" class="btn" @click="toggleMic">
        {{ micEnabled ? "关闭麦克风" : "开启麦克风" }}
      </button>
      <button v-if="isCalling && callType === 'video'" class="btn" @click="toggleCamera">
        {{ cameraEnabled ? "关闭摄像头" : "开启摄像头" }}
      </button>
    </div>

    <!-- 视频区域 -->
    <div class="video-section">
      <div class="video-container">
        <div class="video-box">
          <h3>本地视频</h3>
          <video ref="localVideo" autoplay muted playsinline></video>
        </div>
        <div class="video-box">
          <h3>远程视频</h3>
          <video ref="remoteVideo" autoplay playsinline></video>
        </div>
      </div>
      <!-- 通话时间在视频旁边 -->
      <div v-if="isCalling && callDuration" class="call-timer">
        ⏱ {{ formattedDuration }}
      </div>
    </div>

    <!-- 🔴 已删除：界面日志输出模块 -->
  </div>
</template>

<script>
import { useOnlineStatus } from '@/composables/useOnlineStatus';

export default {
  name: "VideoCallPage",
  data() {
    return {
      BACKEND_URL: import.meta.env.VITE_API_BASE,          // ✅ 来自 env
      WS_BASE_URL: import.meta.env.VITE_WS_PRIVATE_URL,    // ✅ 来自 env
      socket: null,
      userId: null,
      peerId: null,
      friends: [],
      blockedUsers: [],
      callType: "video",
      localStream: null,
      pc: null,
      cacheIceCandidates: [],
      callStatus: "未通话",
      isCalling: false,

      // 🔴 已删除：logMessages（不再需要存储日志用于界面渲染）
      
      // ✅ 新增
      callDuration: 0,
      timer: null,
      micEnabled: true,
      cameraEnabled: true,
      
      // 来电状态
      incomingCall: false,
      
      // 发起通话超时定时器
      callTimeout: null,
      
      // 全局在线状态管理
      onlineStatusCleanup: null,
    };
  },
  setup() {
    const { initOnlineWS, addStatusListener, getUserOnlineStatus, updateFriends } = useOnlineStatus();
    
    return {
      initOnlineWS,
      addStatusListener,
      getUserOnlineStatus,
      updateFriends
    };
  },
  computed: {
    selectedFriendText() {
      const friend = this.friends.find((f) => f.id === this.peerId);
      return friend
        ? `${friend.nickname || friend.username} (ID: ${friend.id})`
        : "未选择";
    },
    formattedDuration() {
      const mins = String(Math.floor(this.callDuration / 60)).padStart(2, "0");
      const secs = String(this.callDuration % 60).padStart(2, "0");
      return `${mins}:${secs}`;
    },
  },
  mounted() {
    this.userId = localStorage.getItem("userId");
    if (!this.userId) {
      alert("未检测到登录信息，请先登录！");
      this.$router.push("/login");
      return;
    }
    
    // 确保在线状态连接已初始化（如果 App.vue 中未初始化）
    this.initOnlineWS();
    
    // 设置在线状态监听器
    this.setupOnlineStatusListener();
    
    this.connectWS();
    this.loadFriends();
  },
  methods: {
    // 设置全局在线状态监听器
    setupOnlineStatusListener() {
      this.onlineStatusCleanup = this.addStatusListener((type, data) => {
        if (type === 'batch_update') {
          // 批量更新在线状态
          this.friends.forEach(f => f.is_online = false);
          data.forEach(user => {
            const friend = this.friends.find(f => f.id === user.user_id);
            if (friend) friend.is_online = user.online;
          });
        } else if (type === 'single_update') {
          // 单个用户状态更新
          const friend = this.friends.find(f => f.id === data.user_id);
          if (friend) friend.is_online = data.online;
        }
      });
    },
    // ✅ 通话计时功能
    startTimer() {
      this.callDuration = 0;
      if (this.timer) clearInterval(this.timer);
      this.timer = setInterval(() => {
        this.callDuration++;
      }, 1000);
    },
    stopTimer() {
      if (this.timer) {
        clearInterval(this.timer);
        this.timer = null;
      }
      this.callDuration = 0;
    },

    // ✅ 麦克风开关
    toggleMic() {
      if (this.localStream) {
        this.localStream.getAudioTracks().forEach((track) => {
          track.enabled = !track.enabled;
          this.micEnabled = track.enabled;
          // 🔵 改为控制台输出
          console.log(track.enabled ? "🎤 麦克风已开启" : "🎤 麦克风已关闭");
        });
      }
    },

    // ✅ 摄像头开关
    toggleCamera() {
      if (this.localStream) {
        this.localStream.getVideoTracks().forEach((track) => {
          track.enabled = !track.enabled;
          this.cameraEnabled = track.enabled;
          // 🔵 改为控制台输出
          console.log(track.enabled ? "📹 摄像头已开启" : "📹 摄像头已关闭");
        });
      }
    },

    playRingtone() {
      const audio = this.$refs.ringtone;
      if (audio) {
        audio.loop = true;
        audio.play().catch((err) => {
          // 🔵 改为控制台输出
          console.log("⚠️ 铃声播放失败：" + err);
        });
      }
    },
    stopRingtone() {
      const audio = this.$refs.ringtone;
      if (audio) {
        audio.pause();
        audio.currentTime = 0;
      }
    },

    // 🔴 重构log方法：从“界面显示”改为“控制台输出”
    log(msg) {
      // 直接输出到浏览器控制台（支持字符串、JSON等格式）
      console.log(msg);
      // 🔴 已删除：原界面日志拼接和滚动逻辑
    },

    // ✅ 处理来电请求
    async handleIncomingCall(data) {
      this.incomingCall = true;
      this.playRingtone();
      this.peerId = data.from_user_id;
      
      // 预处理媒体流和连接
      await this.initLocalStream();
      await this.createPeerConnection();
      await this.pc.setRemoteDescription(new RTCSessionDescription(data.data));
      await this.processCachedIceCandidates();
      
      // 显示来电界面
      this.showIncomingCallDialog(data.from_user_id);
    },

    // ✅ 显示来电对话框
    showIncomingCallDialog(fromUserId) {
      const friend = this.friends.find(f => f.id == fromUserId);
      const callerName = friend ? (friend.nickname || friend.username) : `用户${fromUserId}`;
      
      // 创建自定义对话框
      const dialog = document.createElement('div');
      dialog.className = 'incoming-call-dialog';
      dialog.innerHTML = `
        <div class="call-overlay">
          <div class="call-dialog">
            <div class="caller-info">
              <div class="caller-avatar">📞</div>
              <h3>${callerName} 来电</h3>
              <p>邀请您进行${this.callType === 'video' ? '视频' : '语音'}通话</p>
            </div>
            <div class="call-actions">
              <button class="btn-reject" onclick="window.rejectCall()">拒绝</button>
              <button class="btn-accept" onclick="window.acceptCall()">接听</button>
            </div>
          </div>
        </div>
      `;
      
      // 添加样式
      const style = document.createElement('style');
      style.textContent = `
        .incoming-call-dialog .call-overlay {
          position: fixed;
          top: 0;
          left: 0;
          width: 100%;
          height: 100%;
          background: rgba(0, 0, 0, 0.8);
          z-index: 9999;
          display: flex;
          justify-content: center;
          align-items: center;
        }
        .incoming-call-dialog .call-dialog {
          background: white;
          border-radius: 20px;
          padding: 30px;
          text-align: center;
          box-shadow: 0 10px 30px rgba(0, 0, 0, 0.3);
          animation: slideUp 0.3s ease;
        }
        .incoming-call-dialog .caller-avatar {
          font-size: 60px;
          margin-bottom: 15px;
        }
        .incoming-call-dialog .caller-info h3 {
          margin: 10px 0;
          color: #333;
          font-size: 24px;
        }
        .incoming-call-dialog .caller-info p {
          margin: 10px 0 20px;
          color: #666;
          font-size: 16px;
        }
        .incoming-call-dialog .call-actions {
          display: flex;
          gap: 20px;
          justify-content: center;
        }
        .incoming-call-dialog .btn-reject {
          background: #dc3545;
          color: white;
          border: none;
          padding: 15px 30px;
          border-radius: 50px;
          font-size: 16px;
          cursor: pointer;
          min-width: 100px;
        }
        .incoming-call-dialog .btn-accept {
          background: #28a745;
          color: white;
          border: none;
          padding: 15px 30px;
          border-radius: 50px;
          font-size: 16px;
          cursor: pointer;
          min-width: 100px;
        }
        @keyframes slideUp {
          from { transform: translateY(50px); opacity: 0; }
          to { transform: translateY(0); opacity: 1; }
        }
      `;
      
      document.head.appendChild(style);
      document.body.appendChild(dialog);
      
      // 设置全局回调函数
      window.acceptCall = () => this.acceptIncomingCall(dialog, style);
      window.rejectCall = () => this.rejectIncomingCall(dialog, style);
      
      // 30秒后自动拒绝
      setTimeout(() => {
        if (document.body.contains(dialog)) {
          this.rejectIncomingCall(dialog, style, '超时未接听');
        }
      }, 30000);
    },

    // ✅ 接听来电
    async acceptIncomingCall(dialog, style) {
      try {
        const answer = await this.pc.createAnswer();
        await this.pc.setLocalDescription(answer);
        this.sendSignal("answer", answer);
        this.isCalling = true;
        this.incomingCall = false;
        this.updateCallStatus(`与 ${this.peerId} 通话中`);
        this.log("✅ 已接听来电");
        this.stopRingtone();
        this.startTimer();

        if (this.callType === "audio" && this.localStream) {
          this.localStream.getVideoTracks().forEach(track => {
            const sender = this.pc.getSenders().find(s => s.track === track);
            if (sender) this.pc.removeTrack(sender);
            track.stop();
            this.log("📹 已彻底移除摄像头（语音通话模式）");
          });
          if (this.$refs.localVideo) {
            this.$refs.localVideo.srcObject = null;
            this.$refs.localVideo.style.display = "none";
          }
        }
        
        // 清理对话框
        this.cleanupCallDialog(dialog, style);
      } catch (err) {
        this.log(`❌ 接听失败：${err.message}`);
        this.rejectIncomingCall(dialog, style, '接听失败');
      }
    },

    // ✅ 拒绝来电
    rejectIncomingCall(dialog, style, reason = '拒绝接听') {
      this.sendSignal("call_rejected", { message: reason });
      this.log(`❌ 已拒绝通话：${reason}`);
      
      // ✅ 立即显示成功消息
      alert(`❌ 已拒绝通话: ${reason}`);
      
      this.incomingCall = false;
      this.stopRingtone();
      this.cleanup();
      this.cleanupCallDialog(dialog, style);
    },

    // ✅ 清理对话框
    cleanupCallDialog(dialog, style) {
      if (document.body.contains(dialog)) {
        document.body.removeChild(dialog);
      }
      if (document.head.contains(style)) {
        document.head.removeChild(style);
      }
      // 清理全局回调
      delete window.acceptCall;
      delete window.rejectCall;
    },

    updateCallStatus(status) {
      this.callStatus = status;
    },

    async connectWS() {
      if (!this.userId) return;
      const wsUrl = `${this.WS_BASE_URL}${this.userId}/`;
      this.socket = new WebSocket(wsUrl);

      this.socket.onopen = () => {
        this.log(`✅ WebSocket 已连接：用户 ${this.userId}`);
      };

      this.socket.onmessage = async (event) => {
        try {
          const data = JSON.parse(event.data);
          
          // 详细的调试日志
          console.log(`📨 收到WebSocket原始数据:`, event.data);
          console.log(`📝 解析后的消息对象:`, {
            type: data.type,
            from_user_id: data.from_user_id,
            to_user_id: data.to_user_id,
            timestamp: new Date().toISOString()
          });
          
          // 日志优化：JSON格式用console.log直接打印对象，更易读
          this.log(`📩 收到消息：`);
          this.log(JSON.stringify(data, null, 2));

          if (data.type === "offer") {
            if (this.isCalling) {
              this.sendSignal("call_rejected", { message: "对方正忙" });
              alert(`📞 用户 ${data.from_user_id} 发起通话，但您当前已有通话`);
              return;
            }
            
            // 处理来电请求
            await this.handleIncomingCall(data);
        } else if (data.type === "answer") {
          // ✅ 清除超时定时器
          if (this.callTimeout) {
            clearTimeout(this.callTimeout);
            this.callTimeout = null;
          }
          
          await this.pc.setRemoteDescription(new RTCSessionDescription(data.data));
          await this.processCachedIceCandidates();
          this.isCalling = true;
          this.updateCallStatus(`与 ${this.peerId} 通话中`);
          this.startTimer(); // ✅ 只有在对方接听后才开始计时
          this.log("✅ 对方已接听，通话建立");
        } else if (data.type === "ice" && data.data) {
          if (this.pc && this.pc.remoteDescription && this.pc.remoteDescription.type) {
            try {
              await this.pc.addIceCandidate(new RTCIceCandidate(data.data));
              this.log("✅ 添加 ICE candidate 成功");
            } catch (err) {
              this.log("❌ 添加 ICE 失败：" + err);
            }
          } else {
            this.cacheIceCandidates.push(data.data);
            this.log("⚠️ 缓存 ICE candidate");
          }
        } else if (data.type === "call_end") {
          // ✅ 清除超时定时器
          if (this.callTimeout) {
            clearTimeout(this.callTimeout);
            this.callTimeout = null;
          }
          
          alert(`📴 对方（用户 ${data.from_user_id}）已挂断通话`);
          this.log(`📴 对方（${data.from_user_id}）已挂断通话，原因：${data.data?.message || "未说明"}`);
          this.stopRingtone();
          this.cleanup();
        } else if (data.type === "call_rejected") {
          // ✅ 清除超时定时器
          if (this.callTimeout) {
            clearTimeout(this.callTimeout);
            this.callTimeout = null;
          }
          
          alert(`❌ 对方（用户 ${data.from_user_id}）拒绝了您的通话`);
          this.log(`❌ 对方（${data.from_user_id}）拒绝通话，原因：${data.data?.message || "未说明"}`);
          this.stopRingtone();
          this.cleanup();
        }
        } catch (error) {
          console.error('🚫 WebSocket消息处理错误:', error);
          this.log(`❌ 处理WebSocket消息失败: ${error.message}`);
        }
      };

      this.socket.onclose = () => {
        this.log("❌ WebSocket 已关闭");
        this.stopRingtone();
        if (this.isCalling) this.cleanup();
      };
      this.socket.onerror = (e) => {
        this.log("⚠️ WebSocket 错误：" + e.message);
      };
    },

    async loadFriends() {
      try {
        const res = await fetch(`${this.BACKEND_URL}/get_friends_and_blocked/`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ id: parseInt(this.userId) }),
        });
        const data = await res.json();
        if (data.status === "success") {
          this.friends = data.friends.map(friend => ({
            ...friend,
            // 从全局状态获取在线状态
            is_online: this.getUserOnlineStatus(friend.id)
          }));
          this.blockedUsers = data.blocked;
          
          // 更新全局好友列表
          this.updateFriends(this.friends);
          
          this.log(`✅ 已加载 ${this.friends.length} 位好友`);
        } else {
          this.log("❌ 加载好友失败: " + data.message);
        }
      } catch (err) {
        this.log("❌ 请求好友列表出错: " + err);
      }
    },

    selectFriend(friend) {
      if (this.isCalling) return alert("当前已有通话中，无法切换通话对象");
      this.peerId = friend.id;
    },

    async initLocalStream() {
      if (this.localStream) {
        this.localStream.getTracks().forEach((track) => track.stop());
        this.localStream = null;
        this.$refs.localVideo.srcObject = null;
      }
      const constraints =
        this.callType === "audio"
          ? { audio: true, video: false }
          : { audio: true, video: { facingMode: "user" } };
      try {
        this.localStream = await navigator.mediaDevices.getUserMedia(constraints);
        this.$refs.localVideo.srcObject = this.localStream;
        this.$refs.localVideo.style.display = this.callType === "audio" ? "none" : "block";
        this.log(`🎥 本地流已获取，类型：${this.callType}`);
      } catch (err) {
        this.log(`❌ 获取本地流失败：${err.message}`);
        alert(`获取音视频权限失败：${err.message}，请检查浏览器权限设置`);
        throw err;
      }
    },

    // ✅ 带 TURN 的 PeerConnection
    async createPeerConnection() {
      if (this.pc) this.pc.close();
      this.pc = new RTCPeerConnection({
        iceServers: [
          { urls: "stun:stun.l.google.com:19302" },
          { urls: "stun:stun1.l.google.com:19302" },
          {
            urls: "turn:frp-ski.com:22520",
            username: "test",
            credential: "123456",
          },
        ],
      });

      if (this.localStream) {
        this.localStream.getTracks().forEach((track) => this.pc.addTrack(track, this.localStream));
      }

      this.pc.ontrack = (event) => {
        this.$refs.remoteVideo.srcObject = event.streams[0];
        this.$refs.remoteVideo.style.display = this.callType === "audio" ? "none" : "block";
        this.log("📹 收到远端视频流");
      };

      this.pc.onicecandidate = (event) => {
        if (event.candidate) {
          // 发送给对方
          this.sendSignal("ice", event.candidate);

          // 打印 candidate 内容
          const c = event.candidate;
          this.log(`📤 发送 ICE 候选：${JSON.stringify(c.toJSON(), null, 2)}`);

          // 判断类型
          if (c.candidate.includes("typ host")) {
            this.log("→ 类型: host (直连 P2P)");
          } else if (c.candidate.includes("typ srflx")) {
            this.log("→ 类型: srflx (STUN 公网 IP)");
          } else if (c.candidate.includes("typ relay")) {
            this.log("→ 类型: relay (TURN 服务器)");
          }
        }
      };

      this.pc.onconnectionstatechange = () => {
        this.log(`🔌 PeerConnection 状态：${this.pc.connectionState}`);
        if (["disconnected", "failed", "closed"].includes(this.pc.connectionState) && this.isCalling) {
          alert("📴 对方已挂断通话");
          this.cleanup();
        }
      };

      this.pc.oniceconnectionstatechange = () => {
        this.log(`❄️ ICE 连接状态：${this.pc.iceConnectionState}`);
      };
    },


    async processCachedIceCandidates() {
      for (const candidate of this.cacheIceCandidates) {
        try {
          await this.pc.addIceCandidate(new RTCIceCandidate(candidate));
          this.log("✅ 添加缓存 ICE candidate 成功");
        } catch (e) {
          this.log(`❌ 添加缓存 ICE 失败：${e.message}`);
        }
      }
      this.cacheIceCandidates = [];
    },

    async startCall() {
      if (this.isCalling) return alert("当前已有通话进行中，无法发起新通话");
      if (this.incomingCall) return alert("正在处理来电，请稍后再试");
      if (!this.peerId) return alert("请先从好友列表中选择通话对象");

      this.cleanup();

      try {
        await this.initLocalStream();
        await this.createPeerConnection();

        const offer = await this.pc.createOffer({
          offerToReceiveAudio: true,
          offerToReceiveVideo: this.callType === "video",
        });
        await this.pc.setLocalDescription(offer);

        this.sendSignal("offer", offer);
        this.isCalling = true;
        this.updateCallStatus(`正在呼叫 ${this.peerId}...`);
        this.log("📞 已向对方发送通话请求");
        // ✅ 不在发起时启动计时器，等接听后再启动
        
        // ✅ 设置60秒超时机制
        this.callTimeout = setTimeout(() => {
          if (this.isCalling && this.callDuration === 0) {
            this.log("⚠️ 通话超时，自动取消");
            alert("🔔 通话超时，对方未接听");
            this.cleanup();
          }
        }, 60000);
        
        // ✅ 额外添加一个短期的检查，确保状态同步
        setTimeout(() => {
          if (this.isCalling && this.callStatus === `正在呼叫 ${this.peerId}...`) {
            console.log('🔍 检查通话状态，确保正常...');
          }
        }, 5000);
      } catch (err) {
        this.log(`❌ 发起通话失败：${err.message}`);
        this.cleanup();
        alert(`发起通话失败：${err.message}`);
      }
    },

    sendSignal(type, data) {
      if (!this.peerId) {
        this.log("⚠️ 未选择通话对象，无法发送信令");
        return;
      }
      if (!this.socket || this.socket.readyState !== WebSocket.OPEN) {
        this.log("⚠️ WebSocket未连接，无法发送信令");
        alert("WebSocket连接已断开，请刷新页面重试");
        return;
      }

      const signalData = {
        type,
        to_user_id: parseInt(this.peerId),
        from_user_id: parseInt(this.userId),
        data,
      };
      
      // 添加详细的调试日志
      console.log(`📝 准备发送信令:`, {
        type: signalData.type,
        to_user_id: signalData.to_user_id,
        from_user_id: signalData.from_user_id,
        dataType: typeof signalData.data,
        timestamp: new Date().toISOString()
      });
      
      const signalDataString = JSON.stringify(signalData);
      console.log(`📡 实际发送的JSON字符串:`, signalDataString);
      
      try {
        this.socket.send(signalDataString);
        this.log(`📤 发送信令成功：类型=${type}，目标用户=${this.peerId}`);
        
        // ✅ 对于 call_rejected 类型，添加特殊日志
        if (type === 'call_rejected') {
          console.log('🚫 发送拒绝信号成功，等待后端转发...');
        }
      } catch (error) {
        this.log(`❌ 发送信令失败：${error.message}`);
        console.error('发送信令错误:', error);
      }
    },

    hangUp() {
      if (!this.isCalling && !this.incomingCall) {
        return alert("当前无正在进行的通话，无需挂断");
      }

      // ✅ 发送挂断信号
      this.sendSignal("call_end", {
        message: "主动挂断通话",
        from_user: this.userId,
      });

      this.cleanup();
      this.stopRingtone();
      alert("📴 已成功挂断通话");
    },

    cleanup() {
      this.isCalling = false;
      this.incomingCall = false;
      this.updateCallStatus("未通话");
      this.cacheIceCandidates = [];
      this.stopTimer(); // ✅ 停止计时
      
      // ✅ 清除超时定时器
      if (this.callTimeout) {
        clearTimeout(this.callTimeout);
        this.callTimeout = null;
        this.log("✅ 已清除通话超时定时器");
      }

      if (this.pc) {
        this.pc.close();
        this.pc = null;
        this.log("🔌 已关闭 PeerConnection");
      }

      if (this.localStream) {
        this.localStream.getTracks().forEach((track) => {
          track.stop();
          this.log(`🎤/📹 已停止本地${track.kind}轨道`);
        });
        this.localStream = null;
        this.$refs.localVideo.srcObject = null;
        this.$refs.localVideo.style.display = "none";
      }

      if (this.$refs.remoteVideo.srcObject) {
        this.$refs.remoteVideo.srcObject.getTracks().forEach((track) => {
          track.stop();
          this.log(`🎤/📹 已停止远程${track.kind}轨道`);
        });
        this.$refs.remoteVideo.srcObject = null;
        this.$refs.remoteVideo.style.display = "none";
      }

      this.log("✅ 通话资源已完全清理");
    },
  },
  beforeUnmount() {
    // 清理在线状态监听器
    if (this.onlineStatusCleanup) {
      this.onlineStatusCleanup();
    }
    
    // 清理通话相关资源
    this.cleanup();
  },
};
</script>

<style scoped>
/* 现代化视频通话样式 */
.chat-app {
  min-height: 100vh;
  background: var(--bg-gradient);
  padding: var(--space-6);
  display: flex;
  flex-direction: column;
  gap: var(--space-6);
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
}

/* 头部标题 */
.chat-app > h2 {
  text-align: center;
  color: var(--text-white);
  margin: 0 0 var(--space-4);
  font-size: 2rem;
  font-weight: 700;
  text-shadow: 0 2px 4px rgba(0, 0, 0, 0.2);
  animation: fadeIn 0.6s ease-out;
}

/* 用户信息卡片 */
.user-info {
  background: rgba(255, 255, 255, 0.95);
  backdrop-filter: blur(20px);
  padding: var(--space-4) var(--space-6);
  border-radius: var(--radius-lg);
  box-shadow: var(--shadow-lg);
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: var(--space-4);
  animation: slideIn 0.6s ease-out;
}

.user-info span {
  font-weight: 600;
  color: var(--text-primary);
}

.call-status {
  color: var(--primary-color) !important;
  font-weight: 700 !important;
  padding: var(--space-2) var(--space-3);
  background: rgba(102, 126, 234, 0.1);
  border-radius: var(--radius-full);
}

/* 好友列表区域 */
.friends-section {
  background: rgba(255, 255, 255, 0.95);
  backdrop-filter: blur(20px);
  border-radius: var(--radius-lg);
  padding: var(--space-6);
  box-shadow: var(--shadow-lg);
  animation: fadeIn 0.8s ease-out;
}

.friends-section h3 {
  margin: 0 0 var(--space-4);
  color: var(--text-primary);
  font-size: 1.3rem;
  font-weight: 700;
  display: flex;
  align-items: center;
  gap: var(--space-2);
}

.friends-section h3::before {
  content: '👥';
  font-size: 1.5rem;
}

.friend-list {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(250px, 1fr));
  gap: var(--space-3);
  max-height: 200px;
  overflow-y: auto;
}

.friend-item {
  background: var(--bg-primary);
  border: 2px solid var(--bg-tertiary);
  border-radius: var(--radius-lg);
  padding: var(--space-4);
  cursor: pointer;
  transition: all var(--transition-normal);
  display: flex;
  align-items: center;
  gap: var(--space-3);
  position: relative;
  overflow: hidden;
}

.friend-item::before {
  content: '';
  position: absolute;
  top: 0;
  left: -100%;
  width: 100%;
  height: 100%;
  background: linear-gradient(90deg, transparent, rgba(102, 126, 234, 0.1), transparent);
  transition: left var(--transition-normal);
}

.friend-item:hover::before {
  left: 100%;
}

.friend-item:hover {
  border-color: var(--primary-color);
  transform: translateY(-2px);
  box-shadow: var(--shadow-md);
}

.friend-item.selected {
  border-color: var(--primary-color);
  background: linear-gradient(135deg, #e0e7ff, #c7d2fe);
  box-shadow: var(--shadow-md);
}

.status-indicator {
  width: 12px;
  height: 12px;
  border-radius: 50%;
  margin-right: var(--space-2);
  position: relative;
  border: 2px solid var(--bg-primary);
}

.status-indicator.online {
  background: var(--success-color);
  box-shadow: 0 0 0 2px rgba(16, 185, 129, 0.3);
  animation: pulse 2s infinite;
}

.status-indicator.offline {
  background: var(--text-light);
}

.online-text {
  color: var(--success-color);
  font-weight: 600;
  font-size: 0.8rem;
}

.offline-text {
  color: var(--text-light);
  font-size: 0.8rem;
}

/* 通话设置 */
.call-settings {
  background: rgba(255, 255, 255, 0.95);
  backdrop-filter: blur(20px);
  border-radius: var(--radius-lg);
  padding: var(--space-6);
  box-shadow: var(--shadow-lg);
  display: flex;
  align-items: center;
  gap: var(--space-4);
  animation: slideIn 0.8s ease-out;
}

.call-settings label {
  font-weight: 600;
  color: var(--text-primary);
  display: flex;
  align-items: center;
  gap: var(--space-2);
  cursor: pointer;
  padding: var(--space-2) var(--space-3);
  border-radius: var(--radius-lg);
  transition: all var(--transition-normal);
}

.call-settings label:hover {
  background: rgba(102, 126, 234, 0.1);
}

.call-settings input[type="radio"] {
  accent-color: var(--primary-color);
  transform: scale(1.2);
}

/* 通话控制 */
.call-controls {
  background: rgba(255, 255, 255, 0.95);
  backdrop-filter: blur(20px);
  border-radius: var(--radius-lg);
  padding: var(--space-6);
  box-shadow: var(--shadow-lg);
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: var(--space-4);
  animation: fadeIn 1s ease-out;
}

.call-controls span {
  font-weight: 600;
  color: var(--text-secondary);
}

.call-controls .btn {
  padding: var(--space-3) var(--space-6);
  border: none;
  border-radius: var(--radius-lg);
  font-weight: 600;
  cursor: pointer;
  transition: all var(--transition-normal);
  display: flex;
  align-items: center;
  gap: var(--space-2);
  position: relative;
  overflow: hidden;
}

.btn.primary {
  background: var(--primary-gradient);
  color: var(--text-white);
}

.btn.primary::before {
  content: '📞';
  margin-right: var(--space-2);
}

.btn.danger {
  background: linear-gradient(135deg, #ef4444, #dc2626);
  color: var(--text-white);
}

.btn.danger::before {
  content: '📞';
  margin-right: var(--space-2);
}

.btn:not(.primary):not(.danger) {
  background: var(--bg-secondary);
  color: var(--text-primary);
  border: 2px solid var(--bg-tertiary);
}

.btn:hover {
  transform: translateY(-2px);
  box-shadow: var(--shadow-lg);
}

.btn:active {
  transform: translateY(0);
}

/* 视频区域 */
.video-section {
  background: rgba(255, 255, 255, 0.95);
  backdrop-filter: blur(20px);
  border-radius: var(--radius-lg);
  padding: var(--space-6);
  box-shadow: var(--shadow-lg);
  animation: fadeIn 1.2s ease-out;
}

.video-container {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
  gap: var(--space-6);
  margin-bottom: var(--space-4);
}

.video-box {
  position: relative;
  background: var(--bg-dark);
  border-radius: var(--radius-lg);
  overflow: hidden;
  box-shadow: var(--shadow-lg);
}

.video-box h3 {
  position: absolute;
  top: var(--space-3);
  left: var(--space-3);
  color: var(--text-white);
  background: rgba(0, 0, 0, 0.5);
  padding: var(--space-2) var(--space-3);
  border-radius: var(--radius-lg);
  font-size: 0.9rem;
  font-weight: 600;
  z-index: 2;
  backdrop-filter: blur(5px);
}

.video-box video {
  width: 100%;
  height: 300px;
  object-fit: cover;
  background: var(--bg-dark);
  border-radius: var(--radius-lg);
}

.call-timer {
  text-align: center;
  font-weight: 700;
  font-size: 1.2rem;
  color: var(--primary-color);
  background: rgba(102, 126, 234, 0.1);
  padding: var(--space-3);
  border-radius: var(--radius-lg);
  display: flex;
  align-items: center;
  justify-content: center;
  gap: var(--space-2);
}

.call-timer::before {
  content: '⏱️';
  font-size: 1.3rem;
}

/* 动画关键帧 */
@keyframes fadeIn {
  from {
    opacity: 0;
    transform: translateY(20px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

@keyframes slideIn {
  from {
    opacity: 0;
    transform: translateX(-30px);
  }
  to {
    opacity: 1;
    transform: translateX(0);
  }
}

@keyframes pulse {
  0%, 100% {
    transform: scale(1);
  }
  50% {
    transform: scale(1.2);
  }
}

/* 响应式设计 */
@media (max-width: 768px) {
  .chat-app {
    padding: var(--space-4);
    gap: var(--space-4);
  }
  
  .chat-app > h2 {
    font-size: 1.5rem;
  }
  
  .friend-list {
    grid-template-columns: 1fr;
    max-height: 150px;
  }
  
  .call-controls {
    justify-content: center;
    text-align: center;
  }
  
  .call-settings {
    flex-direction: column;
    align-items: stretch;
    text-align: center;
  }
  
  .video-container {
    grid-template-columns: 1fr;
    gap: var(--space-4);
  }
  
  .video-box video {
    height: 250px;
  }
  
  .user-info {
    flex-direction: column;
    text-align: center;
    gap: var(--space-2);
  }
}

@media (max-width: 480px) {
  .chat-app {
    padding: var(--space-3);
  }
  
  .friends-section,
  .call-settings,
  .call-controls,
  .video-section {
    padding: var(--space-4);
  }
  
  .friend-item {
    padding: var(--space-3);
  }
  
  .btn {
    padding: var(--space-2) var(--space-4);
    font-size: 0.9rem;
  }
  
  .video-box video {
    height: 200px;
  }
  
  .call-timer {
    font-size: 1rem;
  }
}
</style>
