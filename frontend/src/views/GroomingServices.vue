<template>
  <div>
    <div class="toolbar">
      <el-button type="primary" @click="openDialog()">新增服务</el-button>
      <el-select v-model="filterCategory" placeholder="分类" clearable style="width: 140px; margin-left: 12px;">
        <el-option label="洗澡" value="bath" />
        <el-option label="美容" value="grooming" />
        <el-option label="医疗" value="medical" />
      </el-select>
    </div>
    <el-table :data="filteredList" size="small" border>
      <el-table-column prop="name" label="服务名称" width="140" />
      <el-table-column prop="category" label="分类" width="100">
        <template #default="{ row }">{{ categoryText(row.category) }}</template>
      </el-table-column>
      <el-table-column prop="duration_minutes" label="时长(分钟)" width="110" />
      <el-table-column prop="price" label="价格" width="100" />
      <el-table-column prop="description" label="说明" />
      <el-table-column prop="is_active" label="状态" width="90">
        <template #default="{ row }">
          <el-tag :type="row.is_active ? 'success' : 'info'" size="small">{{ row.is_active ? '启用' : '停用' }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column label="操作" width="140">
        <template #default="{ row }">
          <el-button size="small" text @click="openDialog(row)">编辑</el-button>
          <el-button size="small" text :type="row.is_active ? 'danger' : 'success'" @click="toggle(row.id)">
            {{ row.is_active ? '停用' : '启用' }}
          </el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog v-model="dialogVisible" :title="form.id ? '编辑服务' : '新增服务'" width="520px">
      <el-form :model="form" label-width="90px">
        <el-form-item label="服务名称"><el-input v-model="form.name" /></el-form-item>
        <el-form-item label="分类">
          <el-select v-model="form.category" style="width: 100%">
            <el-option label="洗澡" value="bath" />
            <el-option label="美容" value="grooming" />
            <el-option label="医疗" value="medical" />
          </el-select>
        </el-form-item>
        <el-form-item label="时长"><el-input-number v-model="form.duration_minutes" :min="1" style="width: 100%" /></el-form-item>
        <el-form-item label="价格"><el-input-number v-model="form.price" :min="0" :precision="2" style="width: 100%" /></el-form-item>
        <el-form-item label="说明"><el-input v-model="form.description" type="textarea" :rows="3" /></el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submit">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { listGroomingServices, createGroomingService, updateGroomingService, deleteGroomingService } from '../api/groomingService.js'

const list = ref([])
const filterCategory = ref('')
const dialogVisible = ref(false)
const form = ref({})

const filteredList = computed(() => {
  if (!filterCategory.value) return list.value
  return list.value.filter(s => s.category === filterCategory.value)
})

function categoryText(c) {
  const map = { bath: '洗澡', grooming: '美容', medical: '医疗' }
  return map[c] || c
}

async function load() {
  list.value = await listGroomingServices()
}

function openDialog(row = null) {
  form.value = row ? { ...row } : { category: 'bath', duration_minutes: 60, price: 0 }
  dialogVisible.value = true
}

async function submit() {
  const data = { ...form.value }
  if (data.id) {
    await updateGroomingService(data.id, data)
  } else {
    await createGroomingService(data)
  }
  dialogVisible.value = false
  await load()
}

async function toggle(id) {
  const row = list.value.find(s => s.id === id)
  const action = row.is_active ? '停用' : '启用'
  await ElMessageBox.confirm(`确认${action}该服务项目？`, '提示', { type: 'warning' })
  await deleteGroomingService(id)
  await load()
}

onMounted(load)
</script>

<style scoped>
.toolbar { margin-bottom: 12px; }
</style>
