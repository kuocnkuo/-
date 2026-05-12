<template>
  <div>
    <h2 style="margin-bottom:20px">📊 数据大屏</h2>

    <el-row :gutter="16" style="margin-bottom:20px">
      <el-col :span="6" v-for="card in statCards" :key="card.label">
        <el-card class="stat-card">
          <div class="stat-top">
            <span class="stat-icon">{{ card.icon }}</span>
            <span class="stat-label">{{ card.label }}</span>
          </div>
          <div class="stat-value">{{ card.value }}</div>
          <div class="stat-sub">{{ card.sub }}</div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="16">
      <el-col :span="12">
        <el-card>
          <template #header>护理等级分布</template>
          <div ref="careChartEl" style="height:220px" />
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card>
          <template #header>今日护理任务（{{ data.today_tasks_done }}/{{ data.today_tasks_total }}）</template>
          <el-progress
            :percentage="data.nursing_completion_rate || 0"
            :color="data.nursing_completion_rate >= 80 ? '#67C23A' : '#E6A23C'"
            :stroke-width="18"
            style="margin: 16px 0"
          />
          <div style="text-align:center;color:#606266;font-size:14px">
            完成率 {{ data.nursing_completion_rate }}%
          </div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, onMounted, nextTick } from 'vue'
import client from '@/api/client'
import * as echarts from 'echarts'
import { ElMessage } from 'element-plus'

const data = ref({})
const careChartEl = ref(null)

const statCards = ref([
  { icon: '🛏️', label: '床位入住率', value: '—', sub: '当前已入住' },
  { icon: '👴', label: '在院老人', value: '—', sub: '活跃档案' },
  { icon: '✅', label: '护理完成率', value: '—', sub: '今日任务' },
  { icon: '💰', label: '本月收款', value: '—', sub: '元' },
])

onMounted(async () => {
  try {
    data.value = await client.get('/dashboard/')
    statCards.value[0].value = `${data.value.occupancy_rate}%`
    statCards.value[0].sub = `${data.value.occupied_beds}/${data.value.total_beds} 床`
    statCards.value[1].value = data.value.active_residents
    statCards.value[2].value = `${data.value.nursing_completion_rate}%`
    statCards.value[2].sub = `${data.value.today_tasks_done}/${data.value.today_tasks_total} 项`
    statCards.value[3].value = `¥${Number(data.value.month_income || 0).toLocaleString()}`

    await nextTick()
    renderCareChart()
  } catch {
    ElMessage.error('加载数据失败')
  }
})

function renderCareChart() {
  if (!careChartEl.value) return
  const chart = echarts.init(careChartEl.value)
  const dist = data.value.care_distribution || {}
  chart.setOption({
    tooltip: { trigger: 'item' },
    series: [{
      type: 'pie',
      radius: ['40%', '70%'],
      data: Object.entries(dist).map(([name, value]) => ({ name, value })),
      label: { formatter: '{b}: {c}人' },
    }],
  })
}
</script>

<style scoped>
.stat-card { cursor: default; }
.stat-top { display: flex; align-items: center; gap: 8px; margin-bottom: 8px; }
.stat-icon { font-size: 24px; }
.stat-label { font-size: 13px; color: #909399; }
.stat-value { font-size: 32px; font-weight: 700; color: #303133; }
.stat-sub { font-size: 12px; color: #C0C4CC; margin-top: 4px; }
</style>
