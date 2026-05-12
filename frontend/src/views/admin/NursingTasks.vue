<template>
  <div>
    <div class="page-toolbar">
      <h2>🧡 护理任务</h2>
      <div style="display:flex;gap:10px">
        <el-date-picker v-model="selectedDate" type="date" value-format="YYYY-MM-DD" placeholder="选择日期" @change="loadTasks" />
        <el-button type="primary" :icon="Plus" @click="showCreate = true">新建任务</el-button>
      </div>
    </div>

    <el-row :gutter="12" style="margin-bottom:16px">
      <el-col :span="8" v-for="stat in taskStats" :key="stat.label">
        <el-card class="stat-mini">
          <div class="stat-num" :style="{color: stat.color}">{{ stat.value }}</div>
          <div class="stat-lbl">{{ stat.label }}</div>
        </el-card>
      </el-col>
    </el-row>

    <el-card v-loading="loading">
      <el-table :data="tasks" stripe>
        <el-table-column prop="scheduled_at" label="计划时间" width="150" />
        <el-table-column prop="resident_id" label="老人编号" width="80" />
        <el-table-column prop="task_type" label="护理项目" />
        <el-table-column label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="row.status === 'done' ? 'success' : row.status === 'skipped' ? 'info' : 'warning'" size="small">
              {{ { pending: '待执行', done: '已完成', skipped: '已跳过' }[row.status] }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="notes" label="备注" />
        <el-table-column label="操作" width="100" fixed="right">
          <template #default="{ row }">
            <el-button
              v-if="row.status === 'pending'"
              size="small"
              type="success"
              text
              @click="completeTask(row)"
            >完成</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <!-- 新建任务弹窗 -->
    <el-dialog v-model="showCreate" title="新建护理任务" width="420px">
      <el-form :model="newTask" label-width="90px">
        <el-form-item label="老人编号">
          <el-input v-model.number="newTask.resident_id" type="number" />
        </el-form-item>
        <el-form-item label="护理项目">
          <el-select v-model="newTask.task_type" style="width:100%">
            <el-option v-for="t in taskTypes" :key="t" :value="t" :label="t" />
          </el-select>
        </el-form-item>
        <el-form-item label="计划时间">
          <el-date-picker v-model="newTask.scheduled_at" type="datetime" value-format="YYYY-MM-DDTHH:mm:ss" style="width:100%" />
        </el-form-item>
        <el-form-item label="备注">
          <el-input v-model="newTask.notes" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showCreate = false">取消</el-button>
        <el-button type="primary" @click="createTask" :loading="creating">创建</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { Plus } from '@element-plus/icons-vue'
import client from '@/api/client'
import { ElMessage } from 'element-plus'

const tasks = ref([])
const loading = ref(false)
const creating = ref(false)
const showCreate = ref(false)
const selectedDate = ref(new Date().toISOString().slice(0, 10))

const taskTypes = ['翻身', '喂食', '服药', '量血压', '量血糖', '清洁', '康复训练', '心理疏导', '活动陪伴']

const newTask = ref({ resident_id: '', task_type: '翻身', scheduled_at: '', notes: '' })

const taskStats = computed(() => [
  { label: '全部任务', value: tasks.value.length, color: '#303133' },
  { label: '已完成', value: tasks.value.filter(t => t.status === 'done').length, color: '#67C23A' },
  { label: '待执行', value: tasks.value.filter(t => t.status === 'pending').length, color: '#E6A23C' },
])

onMounted(() => loadTasks())

async function loadTasks() {
  loading.value = true
  try {
    tasks.value = await client.get('/nursing/tasks', { params: { date_str: selectedDate.value } })
  } catch {
    ElMessage.error('加载失败')
  } finally {
    loading.value = false
  }
}

async function completeTask(task) {
  await client.patch(`/nursing/tasks/${task.id}/complete`)
  ElMessage.success('任务已标记完成')
  await loadTasks()
}

async function createTask() {
  if (!newTask.value.resident_id || !newTask.value.scheduled_at) return ElMessage.warning('请填写完整')
  creating.value = true
  try {
    await client.post('/nursing/tasks', newTask.value)
    ElMessage.success('任务创建成功')
    showCreate.value = false
    await loadTasks()
  } catch (e) {
    ElMessage.error(e || '创建失败')
  } finally {
    creating.value = false
  }
}
</script>

<style scoped>
.page-toolbar { display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px; }
.stat-mini { text-align: center; }
.stat-num { font-size: 28px; font-weight: 700; }
.stat-lbl { font-size: 13px; color: #909399; margin-top: 4px; }
</style>
