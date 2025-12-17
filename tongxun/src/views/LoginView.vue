<template>
  <div class="view-container">
    <LoginRegister />
  </div>
</template>

<script>
import LoginRegister from '@/components/LoginRegister.vue';

export default {
  name: 'LoginView',
  components: { LoginRegister }
};
</script>

<style scoped>
.view-container {
  height: 100vh;
  background: #f5f6fa;
}
</style>
