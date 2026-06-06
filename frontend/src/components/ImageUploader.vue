<template>
  <div
    class="uploader"
    :class="{ dragging }"
    @dragover.prevent="dragging = true"
    @dragleave="dragging = false"
    @drop.prevent="handleDrop"
  >
    <div v-if="!preview" class="upload-area">
      <el-icon :size="48" color="#c0c4cc"><UploadFilled /></el-icon>
      <p class="upload-text">拖拽图片到此处，或点击选择</p>
      <input
        type="file"
        accept="image/*"
        class="file-input"
        @change="handleFileChange"
      />
    </div>
    <div v-else class="preview-area">
      <img :src="preview" class="preview-img" />
      <div class="preview-actions">
        <el-button size="small" @click="clear">清除</el-button>
        <el-button type="primary" size="small" :loading="loading" @click="doSearch">搜索相似图</el-button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { UploadFilled } from '@element-plus/icons-vue'

const emit = defineEmits(['search'])
const props = defineProps({ loading: Boolean })

const dragging = ref(false)
const preview = ref(null)
const selectedFile = ref(null)

function handleDrop(e) {
  dragging.value = false
  const file = e.dataTransfer.files[0]
  if (file && file.type.startsWith('image/')) {
    selectFile(file)
  }
}

function handleFileChange(e) {
  const file = e.target.files[0]
  if (file) selectFile(file)
}

function selectFile(file) {
  selectedFile.value = file
  preview.value = URL.createObjectURL(file)
  doSearch()
}

function clear() {
  preview.value = null
  selectedFile.value = null
}

function doSearch() {
  if (selectedFile.value) {
    emit('search', selectedFile.value)
  }
}
</script>

<style scoped>
.uploader {
  position: relative;
  border: 2px dashed #dcdfe6;
  border-radius: 8px;
  padding: 40px;
  text-align: center;
  transition: all 0.3s;
  cursor: pointer;
}
.uploader.dragging {
  border-color: #409eff;
  background: #ecf5ff;
}
.upload-area {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 12px;
}
.upload-text {
  color: #909399;
  font-size: 14px;
}
.file-input {
  position: absolute;
  inset: 0;
  opacity: 0;
  cursor: pointer;
}
.preview-area {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 16px;
}
.preview-img {
  max-width: 300px;
  max-height: 300px;
  border-radius: 4px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
}
.preview-actions {
  display: flex;
  gap: 12px;
}
</style>
