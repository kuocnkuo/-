<template>
  <div>
    <div class="page-toolbar">
      <h2>💰 收费账单</h2>
    </div>

    <el-card>
      <div style="display:flex;gap:12px;margin-bottom:16px;flex-wrap:wrap">
        <el-input v-model="residentId" placeholder="输入老人编号" style="width:180px" type="number" />
        <el-button type="primary" @click="loadAccount" :loading="loading">查询</el-button>
        <el-button type="success" @click="showSetup = true">创建账户</el-button>
      </div>

      <!-- 账户信息 -->
      <div v-if="account">
        <el-descriptions :title="`老人编号 ${account.resident_id} — 账户信息`" :column="2" border>
          <el-descriptions-item label="当前余额">
            <span :class="{ danger: account.balance < 0 }">¥{{ account.balance }}</span>
          </el-descriptions-item>
          <el-descriptions-item label="月费合计">¥{{ account.total_monthly }}/月</el-descriptions-item>
          <el-descriptions-item label="床位费">¥{{ account.monthly_bed_fee }}/月</el-descriptions-item>
          <el-descriptions-item label="护理费">¥{{ account.nursing_fee }}/月</el-descriptions-item>
          <el-descriptions-item label="餐饮费">¥{{ account.meal_fee }}/月</el-descriptions-item>
        </el-descriptions>

        <div style="margin:16px 0;display:flex;gap:10px">
          <el-button type="success" @click="openTx('payment')">登记缴费</el-button>
          <el-button type="danger" plain @click="openTx('charge')">登记收费</el-button>
        </div>

        <el-table :data="transactions" stripe size="small">
          <el-table-column prop="date" label="日期" width="140" />
          <el-table-column label="类型" width="70">
            <template #default="{ row }">
              <el-tag :type="row.type === 'payment' ? 'success' : row.type === 'refund' ? 'warning' : 'danger'" size="small">
                {{ { charge: '收费', payment: '缴费', refund: '退款' }[row.type] }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="description" label="说明" />
          <el-table-column label="金额" width="100">
            <template #default="{ row }">
              <span :class="row.type === 'charge' ? 'red' : 'green'">
                {{ row.type === 'charge' ? '-' : '+' }}¥{{ Math.abs(row.amount) }}
              </span>
            </template>
          </el-table-column>
        </el-table>
      </div>
    </el-card>

    <!-- 缴费/收费弹窗 -->
    <el-dialog v-model="showTx" :title="txType === 'payment' ? '登记缴费' : '登记收费'" width="380px">
      <el-form :model="txForm" label-width="80px">
        <el-form-item label="金额(元)">
          <el-input v-model.number="txForm.amount" type="number" />
        </el-form-item>
        <el-form-item label="说明">
          <el-input v-model="txForm.description" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showTx = false">取消</el-button>
        <el-button :type="txType === 'payment' ? 'success' : 'danger'" @click="submitTx" :loading="txLoading">确认</el-button>
      </template>
    </el-dialog>

    <!-- 创建账户弹窗 -->
    <el-dialog v-model="showSetup" title="创建账户" width="400px">
      <el-form :model="setupForm" label-width="90px">
        <el-form-item label="老人编号"><el-input v-model.number="setupForm.resident_id" type="number" /></el-form-item>
        <el-form-item label="床位费/月"><el-input v-model.number="setupForm.monthly_bed_fee" type="number" /></el-form-item>
        <el-form-item label="护理费/月"><el-input v-model.number="setupForm.nursing_fee" type="number" /></el-form-item>
        <el-form-item label="餐饮费/月"><el-input v-model.number="setupForm.meal_fee" type="number" /></el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showSetup = false">取消</el-button>
        <el-button type="primary" @click="createAccount" :loading="setupLoading">创建</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import client from '@/api/client'
import { ElMessage } from 'element-plus'

const residentId = ref('')
const account = ref(null)
const transactions = ref([])
const loading = ref(false)
const showTx = ref(false)
const txType = ref('payment')
const txLoading = ref(false)
const txForm = ref({ amount: 0, description: '' })
const showSetup = ref(false)
const setupLoading = ref(false)
const setupForm = ref({ resident_id: '', monthly_bed_fee: 0, nursing_fee: 0, meal_fee: 0 })

async function loadAccount() {
  if (!residentId.value) return
  loading.value = true
  try {
    account.value = await client.get(`/billing/accounts/${residentId.value}`)
    transactions.value = await client.get(`/billing/accounts/${residentId.value}/transactions`)
  } catch {
    ElMessage.error('账户不存在或查询失败')
    account.value = null
  } finally {
    loading.value = false
  }
}

function openTx(type) {
  txType.value = type
  txForm.value = { amount: 0, description: '' }
  showTx.value = true
}

async function submitTx() {
  txLoading.value = true
  try {
    await client.post(`/billing/accounts/${account.value.resident_id}/transactions`, {
      amount: txForm.value.amount,
      transaction_type: txType.value,
      description: txForm.value.description,
    })
    ElMessage.success('记录成功')
    showTx.value = false
    await loadAccount()
  } catch (e) {
    ElMessage.error(e || '操作失败')
  } finally {
    txLoading.value = false
  }
}

async function createAccount() {
  setupLoading.value = true
  try {
    await client.post('/billing/accounts', setupForm.value)
    ElMessage.success('账户创建成功')
    showSetup.value = false
    residentId.value = setupForm.value.resident_id
    await loadAccount()
  } catch (e) {
    ElMessage.error(e || '创建失败')
  } finally {
    setupLoading.value = false
  }
}
</script>

<style scoped>
.page-toolbar { display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px; }
.danger { color: #F56C6C; font-weight: 700; }
.red { color: #F56C6C; font-weight: 600; }
.green { color: #67C23A; font-weight: 600; }
</style>
