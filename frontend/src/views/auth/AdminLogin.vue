<template>
  <div class="login-page">
    <el-card class="login-card">
      <div class="logo">
        <el-icon size="48" color="#409EFF"><House /></el-icon>
        <h1>养老院管理系统</h1>
        <p class="subtitle">机构管理员登录</p>
      </div>
      <el-form :model="form" @submit.prevent="handleLogin" label-position="top">
        <el-form-item label="手机号">
          <el-input v-model="form.phone" placeholder="请输入手机号" size="large" clearable>
            <template #prefix><el-icon><Phone /></el-icon></template>
          </el-input>
        </el-form-item>
        <el-form-item label="密码">
          <el-input v-model="form.password" type="password" placeholder="请输入密码" size="large" show-password>
            <template #prefix><el-icon><Lock /></el-icon></template>
          </el-input>
        </el-form-item>
        <el-button type="primary" size="large" style="width:100%" :loading="loading" native-type="submit">
          登 录
        </el-button>
      </el-form>
      <div class="portal-link">
        <span>家属/老人？</span>
        <el-link type="primary" @click="$router.push('/portal-login')">点此进入家属门户</el-link>
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { ElMessage } from 'element-plus'

const router = useRouter()
const auth = useAuthStore()
const loading = ref(false)
const form = ref({ phone: '', password: '' })

async function handleLogin() {
  if (!form.value.phone || !form.value.password) return ElMessage.warning('请填写完整')
  loading.value = true
  try {
    await auth.adminLogin(form.value.phone, form.value.password)
    router.push('/admin')
  } catch (e) {
    ElMessage.error(e || '登录失败')
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.login-page { min-height: 100vh; display: flex; align-items: center; justify-content: center; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); }
.login-card { width: 420px; padding: 16px; border-radius: 16px; }
.logo { text-align: center; margin-bottom: 32px; }
.logo h1 { margin: 12px 0 4px; font-size: 22px; color: #303133; }
.subtitle { color: #909399; font-size: 14px; }
.portal-link { margin-top: 16px; text-align: center; font-size: 14px; color: #909399; }
</style>
