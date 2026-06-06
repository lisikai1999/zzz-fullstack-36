<template>
  <div class="library-view">
    <div class="page-header">
      <h2 class="page-title">指纹图片库</h2>
      <el-upload
        :show-file-list="false"
        :before-upload="handleUpload"
        accept="image/*"
        multiple
      >
        <el-button type="primary" :icon="Upload">添加到图库</el-button>
      </el-upload>
    </div>

    <div class="card-section">
      <el-row :gutter="16">
        <el-col
          v-for="img in images"
          :key="img.id"
          :xs="12" :sm="8" :md="6" :lg="4"
        >
          <ImageCard :image="img" @delete="handleDelete" />
        </el-col>
      </el-row>

      <el-empty v-if="images.length === 0 && !loading" description="图库为空，请上传图片" />

      <div class="pagination" v-if="total > pageSize">
        <el-pagination
          v-model:current-page="page"
          :page-size="pageSize"
          :total="total"
          layout="prev, pager, next"
          @current-change="loadImages"
        />
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { Upload } from '@element-plus/icons-vue'
import { getImages, uploadImage, deleteImage } from '../api'
import ImageCard from '../components/ImageCard.vue'

const images = ref([])
const page = ref(1)
const pageSize = 24
const total = ref(0)
const loading = ref(false)

async function loadImages() {
  loading.value = true
  try {
    const { data } = await getImages(page.value, pageSize)
    images.value = data.items
    total.value = data.total
  } finally {
    loading.value = false
  }
}

async function handleUpload(file) {
  try {
    await uploadImage(file)
    ElMessage.success('上传成功')
    await loadImages()
  } catch (err) {
    ElMessage.error('上传失败: ' + (err.response?.data?.detail || err.message))
  }
  return false
}

async function handleDelete(id) {
  try {
    await deleteImage(id)
    ElMessage.success('删除成功')
    await loadImages()
  } catch (err) {
    ElMessage.error('删除失败')
  }
}

onMounted(loadImages)
</script>

<style scoped>
.page-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 20px;
}
.pagination {
  margin-top: 20px;
  display: flex;
  justify-content: center;
}
</style>
