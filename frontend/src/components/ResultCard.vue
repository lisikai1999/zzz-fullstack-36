<template>
  <div class="result-card" @click="$emit('compare')">
    <div class="card-image">
      <img :src="result.thumbnail_url" :alt="result.original_filename" />
    </div>
    <div class="card-body">
      <div class="card-title">{{ result.original_filename }}</div>
      <div class="card-score">
        <el-progress
          :percentage="Math.round(result.similarity_score * 100)"
          :color="scoreColor"
          :stroke-width="8"
        />
      </div>
      <div class="card-meta">
        <ReasoningBadge :reasoning="result.reasoning" />
        <span class="distances">
          P:{{ result.hamming_distance_phash }} D:{{ result.hamming_distance_dhash }}
        </span>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import ReasoningBadge from './ReasoningBadge.vue'

const props = defineProps({ result: { type: Object, required: true } })
defineEmits(['compare'])

const scoreColor = computed(() => {
  const s = props.result.similarity_score
  if (s >= 0.8) return '#f56c6c'
  if (s >= 0.6) return '#e6a23c'
  return '#67c23a'
})
</script>

<style scoped>
.result-card {
  background: #fff;
  border: 1px solid #e4e7ed;
  border-radius: 8px;
  overflow: hidden;
  cursor: pointer;
  transition: box-shadow 0.2s;
}
.result-card:hover {
  box-shadow: 0 4px 16px rgba(0,0,0,0.1);
}
.card-image {
  height: 160px;
  overflow: hidden;
  background: #f5f7fa;
  display: flex;
  align-items: center;
  justify-content: center;
}
.card-image img {
  max-width: 100%;
  max-height: 100%;
  object-fit: contain;
}
.card-body {
  padding: 12px;
}
.card-title {
  font-size: 13px;
  color: #606266;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  margin-bottom: 8px;
}
.card-score {
  margin-bottom: 8px;
}
.card-meta {
  display: flex;
  align-items: center;
  justify-content: space-between;
}
.distances {
  font-size: 12px;
  color: #909399;
}
</style>
