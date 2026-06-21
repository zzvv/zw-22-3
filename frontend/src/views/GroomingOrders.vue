<template>
  <div>
    <div class="toolbar">
      <el-button type="primary" @click="openDialog()">新建订单</el-button>
      <el-select v-model="filterStatus" placeholder="状态筛选" clearable style="width: 140px; margin-left: 12px;">
        <el-option label="待处理" value="pending" />
        <el-option label="进行中" value="in_progress" />
        <el-option label="已完成" value="completed" />
        <el-option label="已结算" value="settled" />
      </el-select>
    </div>
    <el-table :data="filteredList" size="small" border>
      <el-table-column prop="pet.name" label="宠物" width="100" />
      <el-table-column prop="pet.owner.name" label="主人" width="100" />
      <el-table-column prop="service.name" label="服务项目" width="120" />
      <el-table-column prop="staff.name" label="服务人员" width="100" />
      <el-table-column prop="appointment_time" label="预约时间" width="160">
        <template #default="{ row }">{{ fmtDateTime(row.appointment_time) }}</template>
      </el-table-column>
      <el-table-column prop="finish_time" label="完成时间" width="160">
        <template #default="{ row }">{{ fmtDateTime(row.finish_time) }}</template>
      </el-table-column>
      <el-table-column prop="price" label="价格" width="90" />
      <el-table-column prop="paid_amount" label="实付" width="90" />
      <el-table-column prop="status" label="状态" width="90">
        <template #default="{ row }">
          <el-tag :type="statusType(row.status)" size="small">{{ statusText(row.status) }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column label="操作" width="260">
        <template #default="{ row }">
          <el-button v-if="row.status === 'pending'" size="small" text type="primary" @click="startOrder(row.id)">开始</el-button>
          <el-button v-if="row.status === 'in_progress'" size="small" text type="success" @click="finishOrder(row.id)">完成</el-button>
          <el-button v-if="row.status === 'completed'" size="small" text type="warning" @click="openSettleDialog(row)">结算</el-button>
          <el-button v-if="row.status === 'pending'" size="small" text @click="openDialog(row)">编辑</el-button>
          <el-button size="small" text type="danger" @click="remove(row.id)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog v-model="dialogVisible" :title="form.id ? '编辑订单' : '新建订单'" width="560px">
      <el-form :model="form" label-width="90px">
        <el-form-item label="宠物">
          <el-select v-model="form.pet_id" filterable style="width: 100%">
            <el-option v-for="p in pets" :key="p.id" :label="p.name + ' - ' + p.owner?.name" :value="p.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="服务项目">
          <el-select v-model="form.service_id" filterable style="width: 100%" @change="onServiceChange">
            <el-option v-for="s in activeServices" :key="s.id" :label="s.name" :value="s.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="服务人员">
          <el-select v-model="form.staff_id" filterable style="width: 100%">
            <el-option v-for="s in staffList" :key="s.id" :label="s.name" :value="s.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="预约时间">
          <el-date-picker v-model="form.appointment_time" type="datetime" value-format="YYYY-MM-DD HH:mm:ss" style="width: 100%" />
        </el-form-item>
        <el-form-item label="价格"><el-input-number v-model="form.price" :min="0" :precision="2" style="width: 100%" /></el-form-item>
        <el-form-item label="备注"><el-input v-model="form.remark" type="textarea" :rows="2" /></el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submit">保存</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="settleDialogVisible" title="结算" width="400px">
      <el-form :model="settleForm" label-width="90px">
        <el-form-item label="应收金额">{{ currentOrder?.price }}</el-form-item>
        <el-form-item label="实付金额"><el-input-number v-model="settleForm.paid_amount" :min="0" :precision="2" style="width: 100%" /></el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="settleDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="doSettle">确认结算</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import {
  listGroomingOrders, createGroomingOrder, updateGroomingOrder,
  startGroomingOrder, finishGroomingOrder, settleGroomingOrder, deleteGroomingOrder
} from '../api/groomingOrder.js'
import { listPets } from '../api/pet.js'
import { listGroomingServices } from '../api/groomingService.js'
import { listStaff } from '../api/staff.js'

const list = ref([])
const pets = ref([])
const services = ref([])
const staffList = ref([])
const filterStatus = ref('')
const dialogVisible = ref(false)
const settleDialogVisible = ref(false)
const form = ref({})
const currentOrder = ref(null)
const settleForm = ref({ paid_amount: 0 })

const activeServices = computed(() => services.value.filter(s => s.is_active))
const filteredList = computed(() => {
  if (!filterStatus.value) return list.value
  return list.value.filter(o => o.status === filterStatus.value)
})

function statusText(s) {
  const map = { pending: '待处理', in_progress: '进行中', completed: '已完成', settled: '已结算' }
  return map[s] || s
}
function statusType(s) {
  const map = { pending: 'info', in_progress: 'primary', completed: 'success', settled: 'warning' }
  return map[s] || ''
}
function fmtDateTime(d) {
  if (!d) return '-'
  return d.replace('T', ' ').substring(0, 16)
}

function onServiceChange(sid) {
  const s = services.value.find(x => x.id === sid)
  if (s) form.value.price = s.price
}

async function load() {
  list.value = await listGroomingOrders()
  pets.value = await listPets()
  services.value = await listGroomingServices()
  staffList.value = await listStaff()
}

function openDialog(row = null) {
  if (row) {
    form.value = { ...row }
  } else {
    const now = new Date()
    now.setMinutes(Math.ceil(now.getMinutes() / 30) * 30)
    const timeStr = now.toISOString().slice(0, 19).replace('T', ' ')
    form.value = { appointment_time: timeStr, price: 0 }
  }
  dialogVisible.value = true
}

async function submit() {
  const data = { ...form.value }
  if (data.id) {
    await updateGroomingOrder(data.id, data)
  } else {
    await createGroomingOrder(data)
  }
  dialogVisible.value = false
  await load()
}

async function startOrder(id) {
  await ElMessageBox.confirm('确认开始服务？', '提示', { type: 'warning' })
  await startGroomingOrder(id)
  await load()
}

async function finishOrder(id) {
  await ElMessageBox.confirm('确认服务已完成？', '提示', { type: 'warning' })
  await finishGroomingOrder(id)
  await load()
}

function openSettleDialog(row) {
  currentOrder.value = row
  settleForm.value.paid_amount = row.price
  settleDialogVisible.value = true
}

async function doSettle() {
  await settleGroomingOrder(currentOrder.value.id, settleForm.value)
  settleDialogVisible.value = false
  await load()
}

async function remove(id) {
  await ElMessageBox.confirm('确认删除该订单？', '提示', { type: 'warning' })
  await deleteGroomingOrder(id)
  await load()
}

onMounted(load)
</script>

<style scoped>
.toolbar { margin-bottom: 12px; }
</style>
