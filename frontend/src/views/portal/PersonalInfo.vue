<template>
  <div>
    <div class="page-header">
      <el-button @click="$router.back()" :icon="ArrowLeft" circle />
      <h2>📋 个人查询资讯</h2>
    </div>

    <el-tabs v-model="activeTab" class="info-tabs">
      <!-- 费用账单 -->
      <el-tab-pane label="💰 费用账单" name="billing">
        <el-card v-if="billing.account" class="summary-card">
          <div class="billing-summary">
            <div class="amount-block">
              <div class="amount" :class="{ danger: billing.account.balance < 0 }">
                ¥{{ billing.account.balance?.toFixed(2) }}
              </div>
              <div class="amount-label">当前余额</div>
            </div>
            <div class="fee-breakdown">
              <div class="fee-row"><span>床位费</span><span>¥{{ billing.account.monthly_bed_fee }}/月</span></div>
              <div class="fee-row"><span>护理费</span><span>¥{{ billing.account.nursing_fee }}/月</span></div>
              <div class="fee-row"><span>餐饮费</span><span>¥{{ billing.account.meal_fee }}/月</span></div>
              <div class="fee-row total"><span>合计</span><span>¥{{ billing.account.total_monthly }}/月</span></div>
            </div>
          </div>
        </el-card>
        <el-timeline v-if="billing.transactions?.length">
          <el-timeline-item
            v-for="t in billing.transactions" :key="t.id"
            :type="t.type === 'payment' ? 'success' : t.type === 'refund' ? 'warning' : 'danger'"
            :timestamp="t.date"
          >
            <div class="tx-item">
              <span>{{ t.type_label }} — {{ t.description }}</span>
              <span class="tx-amount" :class="t.type === 'charge' ? 'red' : 'green'">
                {{ t.type === 'charge' ? '-' : '+' }}¥{{ Math.abs(t.amount) }}
              </span>
            </div>
          </el-timeline-item>
        </el-timeline>
        <el-empty v-else description="暂无交易记录" />
      </el-tab-pane>

      <!-- 健康体征 -->
      <el-tab-pane label="🩺 健康体征" name="health">
        <el-card v-if="health.records?.length">
          <div ref="chartEl" style="height:240px" />
          <el-table :data="health.records" size="small" style="margin-top:16px">
            <el-table-column prop="date" label="日期" width="70" />
            <el-table-column prop="bp" label="血压" width="90" />
            <el-table-column prop="heart_rate" label="心率" width="70" />
            <el-table-column prop="temperature" label="体温" width="70" />
            <el-table-column prop="blood_sugar" label="血糖" width="70" />
            <el-table-column prop="spo2" label="血氧%" />
          </el-table>
        </el-card>
        <el-empty v-else description="暂无体征记录" />
      </el-tab-pane>

      <!-- 用药记录 -->
      <el-tab-pane label="💊 用药记录" name="medications">
        <div v-if="medications.medications?.length">
          <el-card v-for="m in medications.medications" :key="m.id" class="med-card">
            <div class="med-header">
              <el-tag :type="m.status === 'active' ? 'success' : 'info'" size="small">
                {{ m.status === 'active' ? '使用中' : '已停药' }}
              </el-tag>
              <h4>{{ m.drug_name }}</h4>
            </div>
            <div class="med-detail">
              <span>{{ m.dosage }}</span>
              <el-divider direction="vertical" />
              <span>{{ m.frequency }}</span>
              <el-divider direction="vertical" />
              <span>开方：{{ m.prescriber }}</span>
            </div>
            <div class="med-records" v-if="m.recent_records?.length">
              <span v-for="r in m.recent_records" :key="r.date" class="med-rec-tag">
                {{ r.date }} {{ r.status }}
              </span>
            </div>
          </el-card>
        </div>
        <el-empty v-else description="暂无用药记录" />
      </el-tab-pane>

      <!-- 诊断记录 -->
      <el-tab-pane label="📋 诊断记录" name="diagnoses">
        <el-timeline v-if="diagnoses.diagnoses?.length">
          <el-timeline-item
            v-for="d in diagnoses.diagnoses" :key="d.id"
            type="primary"
            :timestamp="d.date"
          >
            <el-card size="small">
              <p class="diag-title">{{ d.description }}</p>
              <p v-if="d.treatment_plan" class="diag-plan">治疗方案：{{ d.treatment_plan }}</p>
              <p v-if="d.follow_up_date" class="diag-followup">复诊日期：{{ d.follow_up_date }}</p>
            </el-card>
          </el-timeline-item>
        </el-timeline>
        <el-empty v-else description="暂无诊断记录" />
      </el-tab-pane>

      <!-- 护理记录 -->
      <el-tab-pane label="🧡 护理记录" name="nursing">
        <el-table v-if="nursing.tasks?.length" :data="nursing.tasks" size="small">
          <el-table-column prop="scheduled_at" label="时间" width="130" />
          <el-table-column prop="task_type" label="护理项目" />
          <el-table-column prop="status" label="状态" width="80">
            <template #default="{ row }">
              <el-tag :type="row.status === '已完成' ? 'success' : 'info'" size="small">{{ row.status }}</el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="notes" label="备注" />
        </el-table>
        <el-empty v-else description="暂无护理记录" />
      </el-tab-pane>
    </el-tabs>
  </div>
</template>

<script setup>
import { ref, onMounted, watch, nextTick } from 'vue'
import { ArrowLeft } from '@element-plus/icons-vue'
import { useAuthStore } from '@/stores/auth'
import client from '@/api/client'
import * as echarts from 'echarts'

const auth = useAuthStore()
const activeTab = ref('billing')
const chartEl = ref(null)
const billing = ref({})
const health = ref({})
const medications = ref({})
const diagnoses = ref({})
const nursing = ref({})

const rid = auth.residentId

onMounted(async () => {
  if (!rid) return
  const [b, h, m, d, n] = await Promise.all([
    client.get(`/portal/billing/${rid}`),
    client.get(`/portal/health/${rid}`),
    client.get(`/portal/medications/${rid}`),
    client.get(`/portal/diagnoses/${rid}`),
    client.get(`/portal/nursing/${rid}`),
  ])
  billing.value = b
  health.value = h
  medications.value = m
  diagnoses.value = d
  nursing.value = n
})

watch([activeTab, health], async ([tab]) => {
  if (tab === 'health' && health.value.records?.length) {
    await nextTick()
    renderChart()
  }
}, { immediate: false })

function renderChart() {
  if (!chartEl.value) return
  const chart = echarts.init(chartEl.value)
  const records = [...(health.value.records || [])].reverse()
  chart.setOption({
    tooltip: { trigger: 'axis' },
    legend: { data: ['收缩压', '舒张压', '心率'] },
    xAxis: { type: 'category', data: records.map(r => r.date) },
    yAxis: { type: 'value' },
    series: [
      { name: '收缩压', type: 'line', smooth: true, data: records.map(r => r.bp_systolic) },
      { name: '舒张压', type: 'line', smooth: true, data: records.map(r => r.bp_diastolic) },
      { name: '心率',   type: 'line', smooth: true, data: records.map(r => r.heart_rate) },
    ],
  })
}
</script>

<style scoped>
.page-header { display: flex; align-items: center; gap: 12px; margin-bottom: 16px; }
.page-header h2 { font-size: 18px; }
.info-tabs { background: #fff; border-radius: 12px; padding: 12px; }
.summary-card { margin-bottom: 16px; }
.billing-summary { display: flex; gap: 24px; align-items: center; flex-wrap: wrap; }
.amount { font-size: 36px; font-weight: 700; color: #67C23A; }
.amount.danger { color: #F56C6C; }
.amount-label { color: #909399; font-size: 13px; }
.fee-breakdown { flex: 1; }
.fee-row { display: flex; justify-content: space-between; padding: 4px 0; font-size: 14px; border-bottom: 1px solid #f0f0f0; }
.fee-row.total { font-weight: 700; border-top: 2px solid #e4e7ed; border-bottom: none; padding-top: 8px; }
.tx-item { display: flex; justify-content: space-between; }
.tx-amount { font-weight: 600; }
.tx-amount.red { color: #F56C6C; }
.tx-amount.green { color: #67C23A; }
.med-card { margin-bottom: 12px; }
.med-header { display: flex; align-items: center; gap: 10px; margin-bottom: 8px; }
.med-header h4 { font-size: 15px; }
.med-detail { font-size: 13px; color: #606266; margin-bottom: 8px; }
.med-records { display: flex; gap: 6px; flex-wrap: wrap; }
.med-rec-tag { font-size: 11px; background: #f0f7ff; color: #409EFF; padding: 2px 8px; border-radius: 10px; }
.diag-title { font-weight: 600; }
.diag-plan, .diag-followup { font-size: 13px; color: #606266; margin-top: 4px; }
</style>
