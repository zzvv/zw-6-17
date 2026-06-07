<template>
  <div>
    <h2>我的订单</h2>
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
      <el-table-column prop="total_amount" label="金额" width="100" />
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
        </template>
      </el-table-column>
      <el-table-column label="操作" width="120">
        <template #default="{ row }">
          <el-button v-if="row.status === 'completed' && !row.rating" size="small" @click="openReview(row)">评价</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog v-model="dialogVisible" title="评价订单" width="500px">
      <el-form :model="reviewForm">
        <el-form-item label="评分">
          <el-rate v-model="reviewForm.rating" />
        </el-form-item>
        <el-form-item label="评价">
          <el-input v-model="reviewForm.review" type="textarea" :rows="3" placeholder="请描述您的服务体验" />
        </el-form-item>
        <el-form-item label="现场照片">
          <el-upload
            v-model:file-list="fileList"
            list-type="picture-card"
            :auto-upload="false"
            :limit="3"
            :on-exceed="handleExceed"
            accept="image/jpeg,image/png,image/gif,image/webp"
            :on-preview="handlePreview"
            :on-remove="handleRemove"
          >
            <el-icon><Plus /></el-icon>
          </el-upload>
          <div style="font-size: 12px; color: #909399;">最多上传3张照片，支持 jpg、png、gif、webp 格式</div>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="submitting" @click="submitReview">提交</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="previewVisible" title="图片预览" width="600px">
      <el-image :src="previewUrl" fit="contain" style="width: 100%; max-height: 500px;" />
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import request from '../../api/request'
import { ElMessage } from 'element-plus'
import { Plus } from '@element-plus/icons-vue'

const API_BASE = 'http://localhost:8000'
const orders = ref([])
const dialogVisible = ref(false)
const currentOrder = ref(null)
const reviewForm = ref({ rating: 5, review: '' })
const fileList = ref([])
const submitting = ref(false)
const previewVisible = ref(false)
const previewUrl = ref('')

function buildImgUrl(url) {
  if (!url) return ''
  if (url.startsWith('http')) return url
  return API_BASE + url
}

function previewList(row) {
  return (row.review_images || []).map(img => buildImgUrl(img.image_url))
}

onMounted(async () => {
  orders.value = await request.get('/orders/my')
})

function statusType(s) {
  const map = { pending: 'warning', assigned: 'info', accepted: 'primary', in_service: '', completed: 'success', cancelled: 'danger' }
  return map[s] || 'info'
}
function statusLabel(s) {
  const map = { pending: '待分配', assigned: '已分配', accepted: '已接受', in_service: '服务中', completed: '已完成', cancelled: '已取消' }
  return map[s] || s
}

function openReview(row) {
  currentOrder.value = row
  reviewForm.value = { rating: 5, review: '' }
  fileList.value = []
  dialogVisible.value = true
}

function handleExceed() {
  ElMessage.warning('最多只能上传3张照片')
}

function handlePreview(file) {
  previewUrl.value = file.url
  previewVisible.value = true
}

function handleRemove() {}

async function submitReview() {
  if (!reviewForm.value.rating) {
    ElMessage.warning('请选择评分')
    return
  }
  submitting.value = true
  try {
    const formData = new FormData()
    formData.append('rating', reviewForm.value.rating)
    if (reviewForm.value.review) {
      formData.append('review', reviewForm.value.review)
    }
    fileList.value.forEach((file) => {
      if (file.raw) {
        formData.append('images', file.raw)
      }
    })
    await request.post('/orders/' + currentOrder.value.id + '/review', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    })
    ElMessage.success('评价成功')
    dialogVisible.value = false
    orders.value = await request.get('/orders/my')
  } finally {
    submitting.value = false
  }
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
