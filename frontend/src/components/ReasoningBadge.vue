<template>
  <el-tag :type="tagType" :size="size" effect="dark">
    {{ label }}
  </el-tag>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  reasoning: { type: Object, required: true },
  size: { type: String, default: 'small' },
})

const label = computed(() => {
  const map = {
    near_identical: '近似拷贝',
    suspected_crop: '疑似裁剪',
    suspected_watermark: '疑似水印',
    suspected_resize: '疑似缩放',
    modified_copy: '修改副本',
    low_similarity: '低相似',
  }
  return map[props.reasoning.verdict] || props.reasoning.verdict
})

const tagType = computed(() => {
  const map = {
    near_identical: 'danger',
    suspected_crop: 'warning',
    suspected_watermark: 'warning',
    suspected_resize: '',
    modified_copy: 'info',
    low_similarity: 'success',
  }
  return map[props.reasoning.verdict] || 'info'
})
</script>
