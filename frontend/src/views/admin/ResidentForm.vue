<template>
  <div>
    <div class="page-toolbar">
      <el-button @click="$router.back()" :icon="ArrowLeft" circle />
      <h2>新建老人档案</h2>
    </div>

    <el-card style="max-width:720px">
      <el-form :model="form" label-width="100px" @submit.prevent="submit">
        <el-row :gutter="16">
          <el-col :span="12">
            <el-form-item label="姓名" required>
              <el-input v-model="form.name" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="性别">
              <el-radio-group v-model="form.gender">
                <el-radio value="male">男</el-radio>
                <el-radio value="female">女</el-radio>
              </el-radio-group>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="出生日期">
              <el-date-picker v-model="form.dob" type="date" value-format="YYYY-MM-DD" style="width:100%" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="身份证号">
              <el-input v-model="form.id_card" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="本人电话">
              <el-input v-model="form.phone" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="家属电话">
              <el-input v-model="form.family_phone" placeholder="用于家属门户登录" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="紧急联系人">
              <el-input v-model="form.emergency_contact" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="紧急电话">
              <el-input v-model="form.emergency_phone" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="护理等级">
              <el-select v-model="form.care_level" style="width:100%">
                <el-option :value="0" label="0级 — 自理" />
                <el-option :value="1" label="1级 — 轻度失能" />
                <el-option :value="2" label="2级 — 中度失能" />
                <el-option :value="3" label="3级 — 重度失能" />
                <el-option :value="4" label="4级 — 失智" />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="24">
            <el-form-item label="备注">
              <el-input v-model="form.notes" type="textarea" :rows="3" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-form-item>
          <el-button type="primary" native-type="submit" :loading="loading">保存档案</el-button>
          <el-button @click="$router.back()">取消</el-button>
        </el-form-item>
      </el-form>
    </el-card>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { ArrowLeft } from '@element-plus/icons-vue'
import { useRouter } from 'vue-router'
import client from '@/api/client'
import { ElMessage } from 'element-plus'

const router = useRouter()
const loading = ref(false)
const form = ref({
  name: '', gender: 'female', dob: '', id_card: '',
  phone: '', family_phone: '', emergency_contact: '',
  emergency_phone: '', care_level: 0, notes: '',
})

async function submit() {
  if (!form.value.name) return ElMessage.warning('请填写姓名')
  loading.value = true
  try {
    const res = await client.post('/residents/', form.value)
    ElMessage.success(`档案创建成功，老人编号：${res.id}`)
    router.push('/admin/residents')
  } catch (e) {
    ElMessage.error(e || '创建失败')
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.page-toolbar { display: flex; align-items: center; gap: 12px; margin-bottom: 20px; }
</style>
