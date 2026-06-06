<template>
  <div class="stats-charts">
    <el-row :gutter="20">
      <el-col :span="12">
        <h4>判定类型分布</h4>
        <div class="chart-area">
          <div
            v-for="(count, verdict) in verdictDistribution"
            :key="verdict"
            class="bar-item"
          >
            <span class="bar-label">{{ verdictLabel(verdict) }}</span>
            <div class="bar-track">
              <div
                class="bar-fill"
                :style="{ width: barWidth(count) + '%', background: verdictColor(verdict) }"
              ></div>
            </div>
            <span class="bar-value">{{ count }}</span>
          </div>
          <el-empty v-if="!Object.keys(verdictDistribution).length" description="暂无数据" :image-size="40" />
        </div>
      </el-col>
      <el-col :span="12">
        <h4>相似度分布</h4>
        <div class="chart-area">
          <div
            v-for="(count, range) in scoreDistribution"
            :key="range"
            class="bar-item"
          >
            <span class="bar-label">{{ range }}</span>
            <div class="bar-track">
              <div
                class="bar-fill"
                :style="{ width: scoreBarWidth(count) + '%', background: '#409eff' }"
              ></div>
            </div>
            <span class="bar-value">{{ count }}</span>
          </div>
          <el-empty v-if="!Object.keys(scoreDistribution).length" description="暂无数据" :image-size="40" />
        </div>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  verdictDistribution: { type: Object, default: () => ({}) },
  scoreDistribution: { type: Object, default: () => ({}) },
})

const maxVerdict = computed(() => Math.max(1, ...Object.values(props.verdictDistribution)))
const maxScore = computed(() => Math.max(1, ...Object.values(props.scoreDistribution)))

function barWidth(count) { return (count / maxVerdict.value) * 100 }
function scoreBarWidth(count) { return (count / maxScore.value) * 100 }

function verdictLabel(v) {
  const map = {
    near_identical: '近似拷贝',
    suspected_crop: '疑似裁剪',
    suspected_watermark: '疑似水印',
    suspected_resize: '疑似缩放',
    modified_copy: '修改副本',
    low_similarity: '低相似',
  }
  return map[v] || v
}

function verdictColor(v) {
  const map = {
    near_identical: '#f56c6c',
    suspected_crop: '#e6a23c',
    suspected_watermark: '#e6a23c',
    suspected_resize: '#909399',
    modified_copy: '#409eff',
    low_similarity: '#67c23a',
  }
  return map[v] || '#409eff'
}
</script>

<style scoped>
.stats-charts h4 {
  font-size: 14px;
  color: #606266;
  margin-bottom: 12px;
}
.chart-area {
  min-height: 100px;
}
.bar-item {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 10px;
}
.bar-label {
  width: 70px;
  font-size: 12px;
  color: #606266;
  text-align: right;
  flex-shrink: 0;
}
.bar-track {
  flex: 1;
  height: 16px;
  background: #f0f2f5;
  border-radius: 4px;
  overflow: hidden;
}
.bar-fill {
  height: 100%;
  border-radius: 4px;
  transition: width 0.4s;
}
.bar-value {
  width: 30px;
  font-size: 12px;
  color: #909399;
}
</style>
