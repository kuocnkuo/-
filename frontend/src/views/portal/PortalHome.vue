<template>
  <div class="portal-home">
    <!-- 老人信息卡片 -->
    <el-card class="resident-card" v-if="summary">
      <div class="resident-info">
        <el-avatar :size="60" icon="UserFilled" style="background:#67C23A" />
        <div class="info-text">
          <h2>{{ summary.resident.name }}</h2>
          <el-space>
            <el-tag type="success">{{ summary.resident.care_level_label }}</el-tag>
            <span class="info-sub">入住：{{ summary.resident.admission_date }}</span>
          </el-space>
        </div>
        <div class="quick-stats">
          <div class="stat">
            <div class="stat-value" :class="{ warning: summary.billing.balance < 0 }">
              ¥{{ summary.billing.balance?.toFixed(0) }}
            </div>
            <div class="stat-label">账户余额</div>
          </div>
          <div class="stat">
            <div class="stat-value">{{ summary.latest_health.bp || '—' }}</div>
            <div class="stat-label">最新血压</div>
          </div>
          <div class="stat">
            <div class="stat-value">{{ summary.active_medications }}</div>
            <div class="stat-label">当前用药</div>
          </div>
        </div>
      </div>
      <div v-if="summary.latest_health.recorded_at" class="health-time">
        体征更新：{{ summary.latest_health.recorded_at }}
      </div>
    </el-card>

    <!-- 两个核心入口 Icon -->
    <div class="icon-grid">
      <!-- Icon 1：个人查询资讯 -->
      <div class="icon-card info-card" @click="$router.push('/portal/info')">
        <div class="icon-wrap info-icon">
          <span class="icon-emoji">📋</span>
        </div>
        <div class="icon-content">
          <h3>个人查询资讯</h3>
          <p class="icon-desc">查看费用账单、医疗体征、<br>用药记录、诊断及护理情况</p>
          <ul class="icon-tags">
            <li>💰 费用账单</li>
            <li>🩺 健康体征</li>
            <li>💊 用药记录</li>
            <li>📋 诊断记录</li>
            <li>🧡 护理记录</li>
          </ul>
        </div>
        <div class="icon-arrow"><el-icon><ArrowRight /></el-icon></div>
      </div>

      <!-- Icon 2：个人 AI 查询专区 -->
      <div class="icon-card ai-card" @click="$router.push('/portal/ai')">
        <div class="icon-wrap ai-icon">
          <span class="icon-emoji">🤖</span>
        </div>
        <div class="icon-content">
          <h3>个人 AI 查询专区</h3>
          <p class="icon-desc">AI 智能健康分析，<br>用药安全查询、生活管理建议</p>
          <ul class="icon-tags">
            <li>📊 健康趋势分析</li>
            <li>💊 用药安全查询</li>
            <li>🏥 护理计划问答</li>
            <li>🌿 生活管理建议</li>
          </ul>
        </div>
        <div class="ai-badge">AI</div>
        <div class="icon-arrow"><el-icon><ArrowRight /></el-icon></div>
      </div>
    </div>

    <!-- 底部提示 -->
    <div class="bottom-tip">
      <el-icon><InfoFilled /></el-icon>
      如有紧急情况，请直接拨打护士站电话或拨打 120
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useAuthStore } from '@/stores/auth'
import client from '@/api/client'
import { ElMessage } from 'element-plus'

const auth = useAuthStore()
const summary = ref(null)

onMounted(async () => {
  if (!auth.residentId) return
  try {
    summary.value = await client.get(`/portal/summary/${auth.residentId}`)
  } catch {
    ElMessage.error('加载信息失败')
  }
})
</script>

<style scoped>
.portal-home { display: flex; flex-direction: column; gap: 20px; }

.resident-card { border-radius: 16px; }
.resident-info { display: flex; align-items: center; gap: 16px; flex-wrap: wrap; }
.info-text { flex: 1; }
.info-text h2 { font-size: 20px; margin-bottom: 6px; }
.info-sub { color: #909399; font-size: 13px; }
.quick-stats { display: flex; gap: 24px; }
.stat { text-align: center; }
.stat-value { font-size: 20px; font-weight: 700; color: #303133; }
.stat-value.warning { color: #F56C6C; }
.stat-label { font-size: 12px; color: #909399; margin-top: 2px; }
.health-time { font-size: 12px; color: #C0C4CC; margin-top: 12px; text-align: right; }

/* 两个 icon 卡片 */
.icon-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }
@media (max-width: 560px) { .icon-grid { grid-template-columns: 1fr; } }

.icon-card {
  position: relative;
  background: #fff;
  border-radius: 20px;
  padding: 24px 20px;
  cursor: pointer;
  display: flex;
  flex-direction: column;
  gap: 12px;
  box-shadow: 0 2px 12px rgba(0,0,0,0.08);
  transition: all 0.25s ease;
  overflow: hidden;
}
.icon-card:hover { transform: translateY(-4px); box-shadow: 0 8px 24px rgba(0,0,0,0.14); }

.icon-wrap { width: 64px; height: 64px; border-radius: 16px; display: flex; align-items: center; justify-content: center; }
.info-icon { background: linear-gradient(135deg, #667eea, #764ba2); }
.ai-icon  { background: linear-gradient(135deg, #f093fb, #f5576c); }
.icon-emoji { font-size: 32px; }

.icon-content h3 { font-size: 18px; font-weight: 700; color: #303133; margin-bottom: 6px; }
.icon-desc { font-size: 13px; color: #606266; line-height: 1.6; }
.icon-tags { margin-top: 12px; list-style: none; display: flex; flex-direction: column; gap: 4px; }
.icon-tags li { font-size: 13px; color: #606266; }

.icon-arrow { position: absolute; right: 16px; top: 50%; transform: translateY(-50%); color: #C0C4CC; font-size: 20px; }
.ai-badge { position: absolute; top: 16px; right: 36px; background: linear-gradient(135deg, #f093fb, #f5576c); color: #fff; font-size: 11px; font-weight: 700; padding: 2px 8px; border-radius: 10px; }

/* 信息卡片左边高亮色 */
.info-card::before { content: ''; position: absolute; left: 0; top: 0; bottom: 0; width: 5px; background: linear-gradient(135deg, #667eea, #764ba2); border-radius: 20px 0 0 20px; }
.ai-card::before  { content: ''; position: absolute; left: 0; top: 0; bottom: 0; width: 5px; background: linear-gradient(135deg, #f093fb, #f5576c); border-radius: 20px 0 0 20px; }

.bottom-tip { text-align: center; color: #909399; font-size: 13px; display: flex; align-items: center; justify-content: center; gap: 6px; padding: 12px; }
</style>
