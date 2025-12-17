import { ref, reactive } from 'vue'

// 全局在线状态管理
const onlineUsers = reactive({})
const friends = ref([])
let wsOnline = null
let heartbeatTimer = null // 心跳定时器
let reconnectTimer = null // 重连定时器
let reconnectAttempts = 0 // 重连尝试次数
const maxReconnectAttempts = 5 // 最大重连次数

// 心跳统计
const heartbeatStats = reactive({
  sent: 0,
  received: 0,
  lastSent: null,
  lastReceived: null,
  isConnected: false
})

// 全局事件监听器
const statusListeners = new Set()

export function useOnlineStatus() {
  const currentUserId = localStorage.getItem('userId')

  // 安全发送消息的方法
  function safeSend(message) {
    if (!wsOnline) {
      console.warn('⚠️ WebSocket 连接不存在')
      return false
    }
    
    if (wsOnline.readyState === WebSocket.OPEN) {
      wsOnline.send(message)
      return true
    } else if (wsOnline.readyState === WebSocket.CONNECTING) {
      // 如果正在连接中，等待连接完成后发送
      setTimeout(() => safeSend(message), 50)
      return true
    } else {
      console.warn('⚠️ WebSocket 连接状态异常:', wsOnline.readyState)
      return false
    }
  }

  // 心跳检测机制
  function startHeartbeat() {
    // 清理之前的定时器
    if (heartbeatTimer) {
      clearInterval(heartbeatTimer)
    }
    
    // 每25秒发送一次ping（小于后端30秒超时）
    heartbeatTimer = setInterval(() => {
      if (wsOnline && wsOnline.readyState === WebSocket.OPEN) {
        safeSend(JSON.stringify({ type: 'ping' }))
        heartbeatStats.sent++
        heartbeatStats.lastSent = new Date().toLocaleTimeString()
        console.log(`💓 发送心跳 ping (第 ${heartbeatStats.sent} 次)`)
      }
    }, 25000) // 25秒一次
    
    console.log('✅ 心跳检测已启动')
  }
  
  function stopHeartbeat() {
    if (heartbeatTimer) {
      clearInterval(heartbeatTimer)
      heartbeatTimer = null
      console.log('❌ 心跳检测已停止')
    }
  }
  
  // 重连机制
  function scheduleReconnect() {
    if (reconnectAttempts >= maxReconnectAttempts) {
      console.error(`❌ 达到最大重连次数 ${maxReconnectAttempts}，停止重连`)
      return
    }
    
    if (reconnectTimer) {
      clearTimeout(reconnectTimer)
    }
    
    const delay = Math.min(1000 * Math.pow(2, reconnectAttempts), 30000) // 指数退避，最多30秒
    console.log(`🔄 ${delay/1000}秒后尝试第 ${reconnectAttempts + 1} 次重连...`)
    
    reconnectTimer = setTimeout(() => {
      reconnectAttempts++
      initOnlineWS()
    }, delay)
  }
  
  function resetReconnectAttempts() {
    reconnectAttempts = 0
    if (reconnectTimer) {
      clearTimeout(reconnectTimer)
      reconnectTimer = null
    }
  }

  // 初始化在线状态 WebSocket 连接
  function initOnlineWS() {
    if (wsOnline && wsOnline.readyState === WebSocket.OPEN) {
      return wsOnline
    }

    if (!currentUserId) {
      console.warn('用户ID不存在，无法建立在线状态连接')
      return null
    }

    const wsUrl = `${import.meta.env.VITE_WS_ONLINE_URL}${currentUserId}/`
    wsOnline = new WebSocket(wsUrl)

    wsOnline.onopen = () => {
      console.log('✅ 全局在线状态 WebSocket 已连接')
      
      // 更新连接状态
      heartbeatStats.isConnected = true
      
      // 重置重连计数器
      resetReconnectAttempts()
      
      // 启动心跳检测
      startHeartbeat()
      
      // 使用安全发送方法
      safeSend(JSON.stringify({ type: 'ping' }))
      safeSend(JSON.stringify({ type: 'online_list', user_id: Number(currentUserId) }))
    }

    wsOnline.onmessage = (e) => {
      const msg = JSON.parse(e.data)
      
      if (msg.type === 'ping') {
        safeSend(JSON.stringify({ type: 'pong' }))
        heartbeatStats.received++
        heartbeatStats.lastReceived = new Date().toLocaleTimeString()
        console.log(`🏓 收到后端 ping，已回复 pong (第 ${heartbeatStats.received} 次)`)
      } else if (msg.type === 'online_status_response') {
        // 更新全局在线状态
        msg.online_friends.forEach(user => {
          onlineUsers[user.user_id] = user.online
        })
        
        // 通知所有监听器
        notifyStatusListeners('batch_update', msg.online_friends)
        
      } else if (msg.type === 'status') {
        // 单个用户状态变化
        onlineUsers[msg.user_id] = !!msg.online
        
        // 通知所有监听器
        notifyStatusListeners('single_update', {
          user_id: msg.user_id,
          online: !!msg.online
        })
        
      } else if (msg.type === 'friend_request') {
        // 通知所有监听器好友请求
        notifyStatusListeners('friend_request', msg)
      }
    }

    wsOnline.onclose = (event) => {
      console.warn('❌ 全局在线状态 WebSocket 已关闭', event.code, event.reason)
      
      // 更新连接状态
      heartbeatStats.isConnected = false
      
      // 停止心跳检测
      stopHeartbeat()
      
      wsOnline = null
      
      // 如果不是正常关闭（代码 1000），则尝试重连
      if (event.code !== 1000) {
        scheduleReconnect()
      }
    }

    wsOnline.onerror = (err) => {
      console.error('⚠️ 全局在线状态 WebSocket 错误:', err)
    }

    return wsOnline
  }

  // 通知所有状态监听器
  function notifyStatusListeners(type, data) {
    statusListeners.forEach(listener => {
      try {
        listener(type, data)
      } catch (err) {
        console.error('状态监听器执行失败:', err)
      }
    })
  }

  // 添加状态监听器
  function addStatusListener(callback) {
    statusListeners.add(callback)
    
    // 返回清理函数
    return () => {
      statusListeners.delete(callback)
    }
  }

  // 获取用户在线状态
  function getUserOnlineStatus(userId) {
    return onlineUsers[userId] || false
  }

  // 批量获取用户在线状态
  function getBatchOnlineStatus(userIds) {
    const result = {}
    userIds.forEach(id => {
      result[id] = onlineUsers[id] || false
    })
    return result
  }

  // 更新好友列表（供其他组件调用）
  function updateFriends(friendsList) {
    friends.value = friendsList
  }

  // 获取好友列表
  function getFriends() {
    return friends.value
  }

  // 关闭连接
  function closeOnlineWS() {
    // 停止心跳检测
    stopHeartbeat()
    
    // 停止重连尝试
    resetReconnectAttempts()
    
    if (wsOnline) {
      wsOnline.close(1000, '用户主动关闭') // 1000表示正常关闭
      wsOnline = null
    }
  }

  // 手动刷新在线状态
  function refreshOnlineStatus() {
    if (wsOnline && wsOnline.readyState === WebSocket.OPEN) {
      safeSend(JSON.stringify({ 
        type: 'online_list', 
        user_id: Number(currentUserId) 
      }))
    } else {
      console.warn('⚠️ WebSocket 连接不可用，无法刷新在线状态')
    }
  }

  return {
    // 状态
    onlineUsers,
    friends,
    heartbeatStats,
    
    // 方法
    initOnlineWS,
    addStatusListener,
    getUserOnlineStatus,
    getBatchOnlineStatus,
    updateFriends,
    getFriends,
    closeOnlineWS,
    refreshOnlineStatus
  }
}