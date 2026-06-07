<template>
  <div>
    <h2>订单管理</h2>
    <el-table :data="orders" border>
      <el-table-column prop="order_no" label="订单号" width="180" />
      <el-table-column prop="status" label="状态" width="100">
        <template #default="{ row }">
          <el-tag :type="statusType(row.status)">{{ statusLabel(row.status) }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="address" label="地址" />
      <el-table-column prop="service_date" label="服务时间" width="160" />
      <el-table-column prop="customer_id" label="客户ID" width="80" />
      <el-table-column prop="worker_id" label="工人ID" width="80" />
      <el-table-column label="评价" width="260">
        <template #default="{ row }">
          <div v-if="row.rating">
            <el-rate :model-value="row.rating" disabled size="small" />
            <div v-if="row.review" style="font-size: 12px; color: #666; margin-top: 4px;">{{ row.review }}</div>
            <div class="thumb-list" v-if="row.review_images && row.review_images.length">
              <el-image
                v-for="(img, idx) in row.review_images.slice(0, 3)"
                :key="img.id"
                :src="buildImgUrl(img.image_url)"
                :preview-src-list="previewList(row)"
                :initial-index="idx"
                fit="cover"
                class="thumb"
              />
            </div>
          </div>
          <span v-else style="color: #999; font-size: 12px;">暂无评价</span>
        </template>
      </el-table-column>
      <el-table-column label="操作" width="160">
        <template #default="{ row }">
          <el-button v-if="row.status === 'pending'" size="small" type="primary" @click="openAssign(row)">分配</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog v-model="dialogVisible" title="分配工人" width="400px">
      <el-select v-model="workerId" placeholder="选择工人" style="width: 100%">
        <el-option v-for="w in workers" :key="w.id" :label="w.real_name + ' (' + w.username + ')'" :value="w.id" />
      </el-select>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submitAssign">确认</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import request from '../../api/request'
import { ElMessage } from 'element-plus'

const API_BASE = 'http://localhost:8000'
const orders = ref([])
const workers = ref([])
const dialogVisible = ref(false)
const currentOrder = ref(null)
const workerId = ref(null)

function buildImgUrl(url) {
  if (!url) return ''
  if (url.startsWith('http')) return url
  return API_BASE + url
}

function previewList(row) {
  return (row.review_images || []).map(img => buildImgUrl(img.image_url))
}

onMounted(async () => {
  orders.value = await request.get('/admin/orders')
  workers.value = await request.get('/admin/users?role=worker')
})

function statusType(s) {
  const map = { pending: 'warning', assigned: 'info', accepted: 'primary', in_service: '', completed: 'success', cancelled: 'danger' }
  return map[s] || 'info'
}
function statusLabel(s) {
  const map = { pending: '待分配', assigned: '已分配', accepted: '已接受', in_service: '服务中', completed: '已完成', cancelled: '已取消' }
  return map[s] || s
}

function openAssign(row) {
  currentOrder.value = row
  workerId.value = null
  dialogVisible.value = true
}

async function submitAssign() {
  await request.post('/admin/orders/' + currentOrder.value.id + '/assign?worker_id=' + workerId.value)
  ElMessage.success('分配成功')
  dialogVisible.value = false
  orders.value = await request.get('/admin/orders')
}
</script>

<style scoped>
.thumb-list {
  display: flex;
  gap: 6px;
  margin-top: 6px;
}
.thumb {
  width: 48px;
  height: 48px;
  border-radius: 4px;
  cursor: pointer;
  border: 1px solid #eee;
}
</style>
