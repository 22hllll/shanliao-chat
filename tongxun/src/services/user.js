// src/services/user.js
import axios from 'axios';

const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE,
  headers: { 'Content-Type': 'application/json' }
});

export function getUserInfo(id) {
  return api.post('/get_userinfo/', { id });
}

/**
 * 发送好友申请
 * @param {number|string} from_user_id  申请者用户ID
 * @param {number|string} to_user_id    被申请者用户ID
 */
export function addFriendRequest(from_user_id, to_user_id) {
  return api.post('/add_friends/', {
    from_user_id,
    to_user_id
  });
}

/**
 * 获取好友申请列表
 * @param {number|string} user_id 当前登录用户 ID
 * @returns Promise<{ status: string, requests: Array }>
 */
export function getFriendRequests(user_id) {
  return api.post('/get_friend_requests/', {
    user_id: Number(user_id)
  });
}

// 确认好友申请（接受）
/**
 * 同意好友申请
 * @param {number|string} fromUserId 发起申请的用户 ID
 * @param {number|string} toUserId   当前登录用户 ID
 */
export async function acceptFriendRequest(fromUserId, toUserId) {
  return api.post('/accept_friends/', {
    from_user_id: Number(fromUserId),
    to_user_id: Number(toUserId),
  });
}

/**
 * 拒绝好友申请
 * @param {number|string} fromUserId 发起申请的用户 ID
 * @param {number|string} toUserId   当前登录用户 ID
 * @returns Promise
 */
export function rejectFriendRequest(fromUserId, toUserId) {
  return api.post('/reject_friends/', {
    from_user_id: Number(fromUserId),
    to_user_id: Number(toUserId)
  });
}

/**
 * 获取好友列表和拉黑列表
 * @param {{ id: string|number }} payload
 * @returns Promise
 */
export function getFriends(payload) {
  // POST /get_friends_and_blocked/  body={ id: "4" }
  return api.post('/get_friends_and_blocked/', payload);
}

/**
 * 删除好友
 * @param {number|string} fromUserId 发起删除操作的用户 ID
 * @param {number|string} toUserId   被删除的好友用户 ID
 * @returns Promise
 */
export function deleteFriend(fromUserId, toUserId) {
  return api.post('/delete_friends/', {
    from_user_id: Number(fromUserId),
    to_user_id: Number(toUserId)
  });
}


/**
 * 拉黑好友
 * @param {number|string} fromUserId 发起拉黑请求的用户 ID
 * @param {number|string} toUserId   被拉黑的用户 ID
 * @returns Promise
 */
export function blockFriendRequest(fromUserId, toUserId) {
  return api.post('/block_friends/', {
    from_user_id: Number(fromUserId),
    to_user_id: Number(toUserId),
  });
}

/**
 * 取消拉黑好友
 * @param {number|string} fromUserId 发起取消拉黑请求的用户 ID
 * @param {number|string} toUserId   被取消拉黑的用户 ID
 * @returns Promise<{ status: string, message: string }>
 */
export function unblockFriend(fromUserId, toUserId) {
  return api.post('/unblock_friends/', {
    from_user_id: Number(fromUserId),
    to_user_id:   Number(toUserId)
  });
}


// 修改昵称
export function updateNickname(id, nickname) {
  return api.post('/change_nickname/', { id, nickname });
}

// 修改密码
export function updatePassword(id, oldPassword, newPassword, email) {
  return api.post('/change_password/', {
    id,
    old_password: oldPassword,
    new_password: newPassword,
    email
  });
}


// 修改简介
//export function updateBio(signature) {
//  return api.post('/change_personal_message/', { signature });
//}
export function updateBio(id, personalMessage) {
  return api.post('/change_personal_message/', {
    id,
    personal_message: personalMessage
  });
}


// 修改头像（multipart 表单上传）
export function updateAvatar(formData) {
  return api.post('/change_avatar/', formData, {
    headers: {
      'Content-Type': 'multipart/form-data'
    }
  });
}


