<template>
  <div>
    <div class="page-toolbar">
      <h2>🏠 床位管理</h2>
      <el-button type="primary" :icon="Plus" @click="showCreate = true">新增房间</el-button>
    </div>

    <el-row :gutter="12" style="margin-bottom:16px">
      <el-col :span="8">
        <el-card class="stat-mini">
          <div class="stat-num">{{ totalBeds }}</div>
          <div class="stat-lbl">总床位数</div>
        </el-card>
      </el-col>
      <el-col :span="8">
        <el-card class="stat-mini">
          <div class="stat-num green">{{ vacantBeds }}</div>
          <div class="stat-lbl">空余床位</div>
        </el-card>
      </el-col>
      <el-col :span="8">
        <el-card class="stat-mini">
          <div class="stat-num red">{{ occupiedBeds }}</div>
          <div class="stat-lbl">已入住</div>
        </el-card>
      </el-col>
    </el-row>

    <div class="room-grid" v-loading="loading">
      <el-card v-for="room in rooms" :key="room.id" class="room-card">
        <div class="room-header">
          <span class="room-number">{{ room.room_number }}</span>
          <el-tag size="small" :type="room.vacant_count > 0 ? 'success' : 'danger'">
            空余 {{ room.vacant_count }}
          </el-tag>
          <el-tag size="small" type="info">{{ { standard: '标准', vip: 'VIP', medical: '医护' }[room.room_type] }}</el-tag>
        </div>
        <div class="bed-list">
          <div
            v-for="bed in room.beds" :key="bed.id"
            :class="['bed-item', bed.status]"
            :title="`${bed.bed_number} — ${{ vacant: '空余', occupied: '已入住', reserved: '预留' }[bed.status]}`"
          >
            {{ bed.bed_number }}
          </div>
        </div>
      </el-card>
    </div>

    <el-dialog v-model="showCreate" title="新增房间" width="380px">
      <el-form :model="newRoom" label-width="90px">
        <el-form-item label="房间号"><el-input v-model="newRoom.room_number" placeholder="如 301" /></el-form-item>
        <el-form-item label="楼层"><el-input v-model.number="newRoom.floor" type="number" /></el-form-item>
        <el-form-item label="房间类型">
          <el-select v-model="newRoom.room_type" style="width:100%">
            <el-option value="standard" label="标准间" />
            <el-option value="vip" label="VIP间" />
            <el-option value="medical" label="医护间" />
          </el-select>
        </el-form-item>
        <el-form-item label="床位数量"><el-input v-model.number="newRoom.bed_count" type="number" /></el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showCreate = false">取消</el-button>
        <el-button type="primary" @click="createRoom" :loading="creating">创建</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { Plus } from '@element-plus/icons-vue'
import client from '@/api/client'
import { ElMessage } from 'element-plus'

const rooms = ref([])
const loading = ref(false)
const showCreate = ref(false)
const creating = ref(false)
const newRoom = ref({ room_number: '', floor: 1, room_type: 'standard', bed_count: 2 })

const totalBeds = computed(() => rooms.value.reduce((s, r) => s + r.beds.length, 0))
const vacantBeds = computed(() => rooms.value.reduce((s, r) => s + r.vacant_count, 0))
const occupiedBeds = computed(() => totalBeds.value - vacantBeds.value)

onMounted(() => loadRooms())

async function loadRooms() {
  loading.value = true
  try {
    rooms.value = await client.get('/beds/rooms')
  } catch {
    ElMessage.error('加载失败')
  } finally {
    loading.value = false
  }
}

async function createRoom() {
  if (!newRoom.value.room_number) return ElMessage.warning('请填写房间号')
  creating.value = true
  try {
    await client.post('/beds/rooms', newRoom.value)
    ElMessage.success('房间创建成功')
    showCreate.value = false
    await loadRooms()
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
.stat-num { font-size: 28px; font-weight: 700; color: #303133; }
.stat-num.green { color: #67C23A; }
.stat-num.red { color: #F56C6C; }
.green { color: #67C23A; }
.red { color: #F56C6C; }
.stat-lbl { font-size: 13px; color: #909399; margin-top: 4px; }
.room-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(200px, 1fr)); gap: 12px; }
.room-card { }
.room-header { display: flex; align-items: center; gap: 8px; margin-bottom: 12px; }
.room-number { font-size: 16px; font-weight: 700; flex: 1; }
.bed-list { display: flex; flex-wrap: wrap; gap: 8px; }
.bed-item { padding: 4px 12px; border-radius: 8px; font-size: 12px; font-weight: 600; cursor: default; }
.bed-item.vacant   { background: #f0f9eb; color: #67C23A; border: 1px solid #b3e19d; }
.bed-item.occupied { background: #fef0f0; color: #F56C6C; border: 1px solid #fab6b6; }
.bed-item.reserved { background: #fdf6ec; color: #E6A23C; border: 1px solid #f3d19e; }
</style>
