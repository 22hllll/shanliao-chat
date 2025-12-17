import { defineConfig, loadEnv } from 'vite';
import vue from '@vitejs/plugin-vue';
import path from 'path';

export default defineConfig(({ mode }) => {
  const env = loadEnv(mode, process.cwd()); // 加载 .env 文件

  return {
    plugins: [vue()],
    resolve: {
      alias: {
        '@': path.resolve(__dirname, './src')
      }
    },
    server: {
      host: '127.0.0.1', // 监听所有网络接口
      // 或者指定特定 IP
      // host: '192.168.1.100',
      port: 5173,
      allowedHosts: ['1106je2gc0367.vicp.fun','frp-boy.com','www.qyxlcz.xyz'],
      proxy: {
        '/api': {
          target: env.VITE_API_BASE,
          changeOrigin: true,
          rewrite: path => path.replace(/^\/api/, '')
        }
      }
    }
  };
});