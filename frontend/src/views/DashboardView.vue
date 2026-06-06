<template>
  <div class="dashboard-view">
    <h2 class="page-title">统计面板</h2>

    <el-row :gutter="20" class="stat-cards">
      <el-col :span="8">
        <div class="stat-card">
          <div class="stat-value">{{ stats.total_images }}</div>
          <div class="stat-label">图库总量</div>
        </div>
      </el-col>
      <el-col :span="8">
        <div class="stat-card">
          <div class="stat-value">{{ stats.total_searches }}</div>
          <div class="stat-label">搜索次数</div>
        </div>
      </el-col>
      <el-col :span="8">
        <div class="stat-card">
          <div class="stat-value">{{ topVerdict }}</div>
          <div class="stat-label">最多判定类型</div>
        </div>
      </el-col>
    </el-row>

    <div class="card-section">
      <h3>判定类型分布</h3>
      <StatsCharts :verdict-distribution="stats.verdict_distribution" :score-distribution="distribution" />
    </div>

    <div class="card-section">
      <h3>最近搜索记录</h3>
      <el-table :data="stats.recent_searches" stripe size="small" style="margin-top: 12px;">
        <el-table-column prop="query_filename" label="查询文件" />
        <el-table-column prop="results_count" label="结果数" width="80" />
        <el-table-column prop="top_score" label="最高分" width="100">
          <template #default="{ row }">
            {{ row.top_score ? (row.top_score * 100).toFixed(1) + '%' : '-' }}
          </template>
        </el-table-column>
        <el-table-column prop="verdict" label="判定" width="140">
          <template #default="{ row }">
            <el-tag :type="verdictColor(row.verdict)" size="small">{{ verdictLabel(row.verdict) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="searched_at" label="时间" width="180" />
      </el-table>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { getStats, getDistribution } from '../api'
import StatsCharts from '../components/StatsCharts.vue'

const stats = ref({ total_images: 0, total_searches: 0, recent_searches: [], verdict_distribution: {} })
const distribution = ref({})

const topVerdict = computed(() => {
  const dist = stats.value.verdict_distribution
  if (!dist || Object.keys(dist).length === 0) return '-'
  return verdictLabel(Object.entries(dist).sort((a, b) => b[1] - a[1])[0][0])
})

function verdictLabel(v) {
  const map = {
    near_identical: '近似拷贝',
    suspected_crop: '疑似裁剪',
    suspected_watermark: '疑似加水印',
    suspected_resize: '疑似缩放',
    modified_copy: '修改副本',
    low_similarity: '低相似',
  }
  return map[v] || v || '-'
}

function verdictColor(v) {
  const map = {
    near_identical: 'danger',
    suspected_crop: 'warning',
    suspected_watermark: 'warning',
    suspected_resize: '',
    modified_copy: 'info',
    low_similarity: 'success',
  }
  return map[v] || 'info'
}

onMounted(async () => {
  const [s, d] = await Promise.all([getStats(), getDistribution()])
  stats.value = s.data
  distribution.value = d.data.score_distribution || {}
})
</script>

<style scoped>
.stat-cards {
  margin-bottom: 20px;
}
.stat-card {
  background: #fff;
  border-radius: 8px;
  padding: 24px;
  text-align: center;
  box-shadow: 0 2px 12px rgba(0,0,0,0.04);
}
.stat-value {
  font-size: 32px;
  font-weight: 700;
  color: #409eff;
}
.stat-label {
  margin-top: 8px;
  color: #909399;
  font-size: 14px;
}
</style>
