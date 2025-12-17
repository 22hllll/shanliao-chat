//index
import { createRouter, createWebHistory } from 'vue-router';
import LoginView from '@/views/LoginView.vue';
import CommunicationView from '@/views/CommunicationView.vue';
import FriendRequests from '@/components/FriendRequests.vue';
import BlockedList from '@/views/BlockedList.vue';
import VideoCall from '@/views/VideoCall.vue';
import OnlineStatusTest from '@/views/OnlineStatusTest.vue';

// 路由配置
const routes = [
  {
    path: '/',
    redirect: '/login' // 默认跳转到登录页
  },

  {
    path: '/login',
    name: 'Login',
    component: LoginView
  },

  {
    path: '/comm',
    name: 'Comm',
    component: CommunicationView
  },

  {
    path: '/profile',
    name: 'Profile',
    component: () => import('@/views/ProfileView.vue')
  },

  { 
    path: '/requests', 
    name: 'FriendRequests', 
    component: FriendRequests 
  },

  {
    path: '/blocked',
    name: 'BlockedList',
    component: BlockedList
  },

    // 修改：VideoCall 路由配置
  {
    path: '/video-call',
    name: 'VideoCall',
    component: VideoCall,
    props: route => ({ from: route.query.from, to: route.query.to }) // 使用 query 参数传递 from 和 to
  },
  
  // 在线状态测试页面
  {
    path: '/online-test',
    name: 'OnlineStatusTest',
    component: OnlineStatusTest
  },
  
  {
    path: '/:pathMatch(.*)*', // 捕获 404
    redirect: '/login'
  }
];

const router = createRouter({
  history: createWebHistory(),
  routes,
  scrollBehavior() {
    return { top: 0 }; // 每次切换页面滚动到顶部
  }
});

export default router;
