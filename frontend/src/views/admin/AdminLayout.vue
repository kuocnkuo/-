<template>
  <el-container class="admin-container">
    <el-aside :width="collapsed ? '64px' : '200px'" class="sidebar">
      <div class="logo-area">
        <el-icon size="28" color="#fff"><House /></el-icon>
        <span v-show="!collapsed" class="logo-text">养老院系统</span>
      </div>
      <el-menu
        :default-active="$route.path"
        background-color="#001529"
        text-color="#ffffffa6"
        active-text-color="#fff"
        :collapse="collapsed"
        router
      >
        <el-menu-item index="/admin/dashboard">
          <el-icon><DataAnalysis /></el-icon><template #title>数据大屏</template>
        </el-menu-item>
        <el-menu-item index="/admin/residents">
          <el-icon><UserFilled /></el-icon><template #title>老人档案</template>
        </el-menu-item>
        <el-menu-item index="/admin/nursing">
          <el-icon><FirstAidKit /></el-icon><template #title>护理任务</template>
        </el-menu-item>
        <el-menu-item index="/admin/billing">
          <el-icon><Money /></el-icon><template #title>收费账单</template>
        </el-menu-item>
        <el-menu-item index="/admin/beds">
          <el-icon><OfficeBuilding /></el-icon><template #title>床位管理</template>
        </el-menu-item>
      </el-menu>
    </el-aside>

    <el-container>
      <el-header class="admin-header">
        <el-button
          :icon="collapsed ? Expand : Fold"
          @click="collapsed = !collapsed"
          text
          style="font-size:20px"
        />
        <div class="header-right">
          <span class="username">{{ auth.userName }}</span>
          <el-tag :type="roleColor" size="small">{{ roleLabel }}</el-tag>
          <el-button type="danger" size="small" @click="logout" plain>退出</el-button>
        </div>
      </el-header>
      <el-main class="admin-main">
        <router-view />
      </el-main>
    </el-container>
  </el-container>
</template>

<script setup>
import { ref, computed } from 'vue'
import { Expand, Fold } from '@element-plus/icons-vue'
import { useAuthStore } from '@/stores/auth'
import { useRouter } from 'vue-router'

const auth = useAuthStore()
const router = useRouter()
const collapsed = ref(false)

const roleLabel = computed(() => ({
  admin: '管理员', nurse: '护士', doctor: '医生', social_worker: '社工'
}[auth.role] || auth.role))

const roleColor = computed(() => ({
  admin: 'danger', nurse: 'success', doctor: 'primary'
}[auth.role] || 'info'))

function logout() {
  auth.logout()
  router.push('/login')
}
</script>

<style scoped>
.admin-container { height: 100vh; }
.sidebar { background: #001529; transition: width 0.2s; overflow: hidden; }
.logo-area { height: 56px; display: flex; align-items: center; justify-content: center; gap: 10px; padding: 0 16px; border-bottom: 1px solid #ffffff1a; }
.logo-text { color: #fff; font-weight: 700; font-size: 15px; white-space: nowrap; }
.admin-header { background: #fff; border-bottom: 1px solid #e4e7ed; display: flex; align-items: center; justify-content: space-between; padding: 0 16px; height: 56px; }
.header-right { display: flex; align-items: center; gap: 10px; }
.username { font-size: 14px; color: #606266; }
.admin-main { background: #f5f7fa; padding: 20px; overflow-y: auto; }
</style>
