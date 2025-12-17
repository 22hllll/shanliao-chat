// src/services/auth.js
import axios from 'axios';

const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE,  // .env 里配置你的后端根地址
  headers: { 'Content-Type': 'application/json' }
});

/**
 * 登录
 * @param {{ username: string, password: string }} payload
 * @returns Promise
 */
export function login(payload) {
  return api.post('/login_user/', payload);
}

/**
 * 注册
 * @param {{ username: string, password: string, email: string, code: string }} payload
 * @returns Promise
 */
export function register(payload) {
  return api.post('/register_user/', payload);
}

/**
 * 发送邮箱验证码
 * @param {{ email: string }} payload
 * @returns Promise
 */
export function sendEmailCode(payload) {
  return api.post('/send_email_code/', payload);
}

/**
 * 验证邮箱验证码
 * @param {{ email: string, code: string, user_id: number }} payload
 * @returns Promise
 */
export function verifyEmailCode(payload) {
  return api.post('/verify_email_code/', payload);
}
