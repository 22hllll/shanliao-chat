import { createApp } from 'vue';
import App from './App.vue';
import router from './router';        // 如果你用 Vue Router
import './styles/variables.css';      // 全局样式

const app = createApp(App);

app.use(router);                      // 可选：如果你有路由
app.mount('#app');
