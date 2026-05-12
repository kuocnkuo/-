<template>
  <div class="portal-wrap">
    <header class="portal-header">
      <div class="header-left">
        <el-icon size="22" color="#fff"><House /></el-icon>
        <span>养老院家属门户</span>
      </div>
      <div class="header-right">
        <span class="user-name">{{ auth.userName }}</span>
        <el-button type="danger" size="small" @click="logout" plain>退出</el-button>
      </div>
    </header>
    <main class="portal-main">
      <router-view />
    </main>
  </div>
</template>

<script setup>
import { useAuthStore } from '@/stores/auth'
import { useRouter } from 'vue-router'

const auth = useAuthStore()
const router = useRouter()

function logout() {
  auth.logout()
  router.push('/portal-login')
}
</script>

<style scoped>
.portal-wrap { min-height: 100vh; display: flex; flex-direction: column; background: #f0f7ff; }
.portal-header { background: linear-gradient(90deg, #43e97b, #38f9d7); padding: 14px 24px; display: flex; justify-content: space-between; align-items: center; color: #fff; font-size: 16px; font-weight: 600; }
.header-left { display: flex; align-items: center; gap: 8px; }
.header-right { display: flex; align-items: center; gap: 12px; }
.user-name { font-size: 14px; }
.portal-main { flex: 1; padding: 24px; max-width: 800px; margin: 0 auto; width: 100%; }
</style>
