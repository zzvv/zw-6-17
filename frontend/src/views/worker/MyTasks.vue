<template>
  <div>
    <h2>我的任务</h2>
    <el-table :data="orders" border>
      <el-table-column prop="order_no" label="订单号" width="180" />
      <el-table-column prop="service_name" label="服务" />
      <el-table-column prop="address" label="地址" />
      <el-table-column prop="service_date" label="服务时间" width="160" />
      <el-table-column prop="status" label="状态" width="100">
        <template #default="{ row }">
          <el-tag :type="statusType(row.status)">{{ statusLabel(row.status) }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column label="客户评价" width="260">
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
      <el-table-column label="操作" width="200">
        <template #default="{ row }">
          <el-button v-if="row.status === 'assigned'" size="small" type="primary" @click="action(row, 'accept')">接受</el-button>
          <el-button v-if="row.status === 'accepted'" size="small" type="primary" @click="action(row, 'start')">开始服务</el-button>
          <el-button v-if="row.status === 'in_service'" size="small" type="success" @click="action(row, 'complete')">完成</el-button>
        </template>
      </el-table-column>
    </el-table>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import request from '../../api/request'
import { ElMessage } from 'element-plus'

const API_BASE = 'http://localhost:8000'
const orders = ref([])

function buildImgUrl(url) {
  if (!url) return ''
  if (url.startsWith('http')) return url
  return API_BASE + url
}

function previewList(row) {
  return (row.review_images || []).map(img => buildImgUrl(img.image_url))
}

onMounted(async () => {
  orders.value = await request.get('/worker/orders')
})

function statusType(s) {
  const map = { pending: 'warning', assigned: 'info', accepted: 'primary', in_service: '', completed: 'success', cancelled: 'danger' }
  return map[s] || 'info'
}
function statusLabel(s) {
  const map = { pending: '待分配', assigned: '已分配', accepted: '已接受', in_service: '服务中', completed: '已完成', cancelled: '已取消' }
  return map[s] || s
}

async function action(row, type) {
  await request.post('/worker/orders/' + row.id + '/' + type)
  ElMessage.success('操作成功')
  orders.value = await request.get('/worker/orders')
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
