<template>
  <div class="login-page">
    <el-card class="login-card">
      <div class="logo">
        <el-icon size="56" color="#67C23A"><UserFilled /></el-icon>
        <h1>家属探视门户</h1>
        <p class="subtitle">查看健康资讯 · AI智慧陪伴</p>
      </div>
      <el-form :model="form" @submit.prevent="handleLogin" label-position="top">
        <el-form-item label="老人编号">
          <el-input v-model="form.residentId" placeholder="请输入老人编号（由工作人员提供）" size="large" type="number">
            <template #prefix><el-icon><Memo /></el-icon></template>
          </el-input>
        </el-form-item>
        <el-form-item label="家属手机号">
          <el-input v-model="form.phone" placeholder="请输入登记的家属手机号" size="large">
            <template #prefix><el-icon><Phone /></el-icon></template>
          </el-input>
        </el-form-item>
        <el-button type="success" size="large" style="width:100%" :loading="loading" native-type="submit">
          进入门户
        </el-button>
      </el-form>
      <div class="admin-link">
        <el-link @click="$router.push('/login')">← 返回管理员登录</el-link>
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
const form = ref({ residentId: '', phone: '' })

async function handleLogin() {
  if (!form.value.residentId || !form.value.phone) return ElMessage.warning('请填写完整信息')
  loading.value = true
  try {
    await auth.portalLogin(form.value.phone, Number(form.value.residentId))
    router.push('/portal')
  } catch (e) {
    ElMessage.error(e || '信息不匹配，请联系工作人员')
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.login-page { min-height: 100vh; display: flex; align-items: center; justify-content: center; background: linear-gradient(135deg, #43e97b 0%, #38f9d7 100%); }
.login-card { width: 420px; padding: 16px; border-radius: 16px; }
.logo { text-align: center; margin-bottom: 32px; }
.logo h1 { margin: 12px 0 4px; font-size: 22px; color: #303133; }
.subtitle { color: #909399; font-size: 14px; }
.admin-link { margin-top: 16px; text-align: center; font-size: 14px; }
</style>
