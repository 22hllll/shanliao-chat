// src/services/chat.js
import axios from 'axios';

const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE,  // 你的后端基础地址 https://101972498yahu.vicp.fun
  headers: { 'Content-Type': 'application/json' }
});

/**
 * 获取私聊历史记录
 * @param {number|string} friendId 好友用户 ID
 * @param {number|string} page 当前页码，默认为1
 * @param {number|string} pageSize 每页条数，默认为20
 * @returns Promise<{ messages: Array }>
 */
export function fetchPrivateChatHistory(friendId, page = "1", pageSize = "100") {
  const userId = localStorage.getItem('userId');
  return api.post('/get_private_chat_history/', {
    user_id: userId,
    friend_id: friendId.toString(),
    page,
    page_size: pageSize
  }).then(res => {
    // 格式化数据方便前端处理
    const messages = (res.data.messages || []).map(msg => ({
      id: msg.id,
      content: msg.content || msg.media_url || '',
      isMine: msg.sender_id.toString() === userId,
      timestamp: msg.timestamp,
      messageType: msg.message_type,
      isRead: msg.is_read
    }));
    return { ...res.data, messages };
  });
}

/**
 * 标记消息为已读
 * @param {number|string} userId 当前登录用户ID
 * @param {number|string} friendId 好友ID
 * @param {Array<number>} messageIds 要标记为已读的消息ID数组
 * @returns Promise<{ updated_count: number, message: string }>
 */
export function markMessagesAsRead(userId, friendId, messageIds) {
  return api.post('/mark_message_as_read/', {
    user_id: userId,
    friend_id: friendId,
    message_ids: messageIds
  }).then(res => res.data);
}

export async function uploadChatFile(file) {
  const formData = new FormData();
  formData.append('file', file);

  try {
    const res = await axios.post(`${import.meta.env.VITE_API_BASE}/upload_files/`, formData);

    if (res.data.status === 'success') {
      // 不再拼接 baseURL，这里直接返回带 download_files 路径的 url
      return `${import.meta.env.VITE_API_BASE}${res.data.file_url}`;
    } else {
      throw new Error(res.data.message || '文件上传失败');
    }
  } catch (error) {
    console.error('文件上传失败：', error);
    throw error;
  }
}

/**
 * 下载大文件（通过后端中转）(暂时没用上)
 * @param {string} fileNameOrUrl 文件名或完整 URL
 */
export async function downloadChatFile(fileNameOrUrl) {
  try {
    // 如果传的是完整 URL（含 http），就直接用
    const isFullUrl = fileNameOrUrl.startsWith('http');

    const link = document.createElement('a');
    link.href = isFullUrl
      ? fileNameOrUrl
      : `${import.meta.env.VITE_API_BASE}/download_files/${encodeURIComponent(fileNameOrUrl)}`;

    link.target = '_blank';
    link.setAttribute('download', decodeURIComponent(fileNameOrUrl.split('/').pop()));
    link.click();
  } catch (err) {
    console.error('下载失败：', err);
    alert('文件下载失败');
  }
}

