<template>
  <div>
    <div class="page-toolbar">
      <h2>👴 老人档案</h2>
      <el-button type="primary" :icon="Plus" @click="$router.push('/admin/residents/new')">新建档案</el-button>
    </div>

    <el-card>
      <div class="filters">
        <el-input v-model="search" placeholder="搜索姓名" style="width:200px" clearable @input="doSearch" />
        <el-select v-model="statusFilter" placeholder="状态" style="width:120px" @change="doSearch">
          <el-option label="在院" value="active" />
          <el-option label="离院" value="discharged" />
          <el-option label="全部" value="" />
        </el-select>
      </div>

      <el-table :data="filtered" stripe style="width:100%" v-loading="loading">
        <el-table-column prop="id" label="编号" width="70" />
        <el-table-column prop="name" label="姓名" width="90" />
        <el-table-column label="性别" width="60">
          <template #default="{ row }">{{ row.gender === 'male' ? '男' : '女' }}</template>
        </el-table-column>
        <el-table-column prop="admission_date" label="入住日期" width="110" />
        <el-table-column label="护理等级" width="100">
          <template #default="{ row }">
            <el-tag :type="levelColor(row.care_level)" size="small">{{ row.care_level_label }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="emergency_contact" label="紧急联系人" />
        <el-table-column prop="emergency_phone" label="联系电话" />
        <el-table-column label="状态" width="80">
          <template #default="{ row }">
            <el-tag :type="row.status === 'active' ? 'success' : 'info'" size="small">
              {{ row.status === 'active' ? '在院' : '离院' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="100" fixed="right">
          <template #default="{ row }">
            <el-button size="small" type="primary" text @click="viewDetail(row)">详情</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { Plus } from '@element-plus/icons-vue'
import { useRouter } from 'vue-router'
import client from '@/api/client'
import { ElMessage } from 'element-plus'

const router = useRouter()
const residents = ref([])
const search = ref('')
const statusFilter = ref('active')
const loading = ref(false)

const filtered = computed(() =>
  residents.value.filter(r =>
    (!search.value || r.name.includes(search.value)) &&
    (!statusFilter.value || r.status === statusFilter.value)
  )
)

onMounted(() => doSearch())

async function doSearch() {
  loading.value = true
  try {
    residents.value = await client.get('/residents/', { params: { status: statusFilter.value || undefined } })
  } catch {
    ElMessage.error('加载失败')
  } finally {
    loading.value = false
  }
}

function levelColor(level) {
  return ['success', 'warning', 'warning', 'danger', 'danger'][level] || 'info'
}

function viewDetail(row) {
  ElMessage.info(`老人编号 ${row.id}，此处可扩展详情页`)
}
</script>

<style scoped>
.page-toolbar { display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px; }
.filters { display: flex; gap: 12px; margin-bottom: 16px; }
</style>
