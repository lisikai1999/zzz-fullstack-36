<template>
  <div class="compare-view">
    <h2 class="page-title">图片对比</h2>

    <div class="card-section">
      <div class="mode-switch">
        <el-radio-group v-model="viewMode" size="small">
          <el-radio-button value="side">并排</el-radio-button>
          <el-radio-button value="overlay">叠加</el-radio-button>
          <el-radio-button value="diff">差异</el-radio-button>
        </el-radio-group>
      </div>

      <ComparisonPanel
        :query-src="querySrc"
        :match-src="matchSrc"
        :mode="viewMode"
      />
    </div>

    <div class="card-section" v-if="matchData">
      <h3 style="margin-bottom: 12px;">检测结论</h3>
      <ReasoningBadge :reasoning="matchData.reasoning" size="large" />
      <p class="explanation">{{ matchData.reasoning.explanation }}</p>

      <el-descriptions :column="2" border size="small" style="margin-top: 16px;">
        <el-descriptions-item label="相似度">{{ (matchData.similarity_score * 100).toFixed(1) }}%</el-descriptions-item>
        <el-descriptions-item label="pHash距离">{{ matchData.hamming_distance_phash }}</el-descriptions-item>
        <el-descriptions-item label="dHash距离">{{ matchData.hamming_distance_dhash }}</el-descriptions-item>
        <el-descriptions-item label="置信度">{{ (matchData.reasoning.confidence * 100).toFixed(0) }}%</el-descriptions-item>
      </el-descriptions>

      <div class="evidence" v-if="matchData.reasoning.evidence.length">
        <h4>证据</h4>
        <el-tag v-for="e in matchData.reasoning.evidence" :key="e" size="small" class="ev-tag">{{ e }}</el-tag>
      </div>
    </div>

    <el-button @click="$router.back()" style="margin-top: 12px;">返回</el-button>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import ComparisonPanel from '../components/ComparisonPanel.vue'
import ReasoningBadge from '../components/ReasoningBadge.vue'

const viewMode = ref('side')
const querySrc = ref('')
const matchSrc = ref('')
const matchData = ref(null)

onMounted(async () => {
  const raw = sessionStorage.getItem('compareData')
  if (raw) {
    const data = JSON.parse(raw)
    matchData.value = data.match

    // For query image: re-create blob URL from the stored one
    querySrc.value = data.queryFile || ''

    // For match image: fetch via API endpoint to avoid cross-origin canvas tainting
    // Use /api/images/{id}/file which returns proper CORS headers
    const matchId = data.match.image_id
    matchSrc.value = `/api/images/${matchId}/file`
  }
})
</script>

<style scoped>
.mode-switch {
  margin-bottom: 16px;
}
.explanation {
  margin-top: 12px;
  color: #606266;
  line-height: 1.6;
}
.evidence {
  margin-top: 16px;
}
.evidence h4 {
  margin-bottom: 8px;
  font-size: 14px;
  color: #909399;
}
.ev-tag {
  margin-right: 8px;
  margin-bottom: 6px;
}
</style>
