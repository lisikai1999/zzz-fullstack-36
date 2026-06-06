<template>
  <el-card :body-style="{ padding: '0' }" class="image-card" shadow="hover">
    <div class="card-image">
      <img :src="`/uploads/${image.filename}`" :alt="image.original_filename" />
    </div>
    <div class="card-info">
      <div class="card-name" :title="image.original_filename">{{ image.original_filename }}</div>
      <div class="card-meta">
        <span>{{ image.width }}x{{ image.height }}</span>
        <span>{{ formatSize(image.file_size) }}</span>
      </div>
      <div class="card-actions">
        <el-popconfirm title="确定删除此图片？" @confirm="$emit('delete', image.id)">
          <template #reference>
            <el-button size="small" type="danger" text :icon="Delete">删除</el-button>
          </template>
        </el-popconfirm>
      </div>
    </div>
  </el-card>
</template>

<script setup>
import { Delete } from '@element-plus/icons-vue'

defineProps({ image: { type: Object, required: true } })
defineEmits(['delete'])

function formatSize(bytes) {
  if (bytes < 1024) return bytes + ' B'
  if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + ' KB'
  return (bytes / (1024 * 1024)).toFixed(1) + ' MB'
}
</script>

<style scoped>
.image-card {
  margin-bottom: 16px;
}
.card-image {
  height: 140px;
  overflow: hidden;
  display: flex;
  align-items: center;
  justify-content: center;
  background: #f5f7fa;
}
.card-image img {
  max-width: 100%;
  max-height: 100%;
  object-fit: contain;
}
.card-info {
  padding: 10px;
}
.card-name {
  font-size: 13px;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  margin-bottom: 4px;
}
.card-meta {
  display: flex;
  justify-content: space-between;
  font-size: 12px;
  color: #909399;
  margin-bottom: 6px;
}
.card-actions {
  text-align: right;
}
</style>
