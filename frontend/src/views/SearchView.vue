<template>
  <div class="search-view">
    <h2 class="page-title">上传查重</h2>

    <div class="card-section">
      <ImageUploader @search="handleSearch" :loading="loading" />
    </div>

    <div v-if="searchResult" class="card-section">
      <div class="result-header">
        <h3>搜索结果</h3>
        <el-tag type="info">
          扫描 {{ searchResult.total_candidates_scanned }} 张候选图，耗时 {{ searchResult.search_time_ms }}ms
        </el-tag>
      </div>

      <div class="query-info">
        <el-descriptions :column="2" border size="small">
          <el-descriptions-item label="pHash">{{ searchResult.query_fingerprint.phash }}</el-descriptions-item>
          <el-descriptions-item label="dHash">{{ searchResult.query_fingerprint.dhash }}</el-descriptions-item>
        </el-descriptions>
      </div>

      <ResultList
        :results="searchResult.results"
        :query-file="queryFile"
        @compare="handleCompare"
      />

      <el-empty v-if="searchResult.results.length === 0" description="未找到相似图片" />
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { searchSimilar } from '../api'
import ImageUploader from '../components/ImageUploader.vue'
import ResultList from '../components/ResultList.vue'

const router = useRouter()
const loading = ref(false)
const searchResult = ref(null)
const queryFile = ref(null)

async function handleSearch(file) {
  loading.value = true
  queryFile.value = file
  try {
    const { data } = await searchSimilar(file)
    searchResult.value = data
  } catch (err) {
    ElMessage.error('搜索失败: ' + (err.response?.data?.detail || err.message))
  } finally {
    loading.value = false
  }
}

function handleCompare(result) {
  sessionStorage.setItem('compareData', JSON.stringify({
    queryFile: queryFile.value ? URL.createObjectURL(queryFile.value) : null,
    match: result,
    queryFingerprint: searchResult.value.query_fingerprint,
  }))
  router.push(`/compare/query/${result.image_id}`)
}
</script>

<style scoped>
.result-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 16px;
}
.result-header h3 {
  font-size: 18px;
  color: #303133;
}
.query-info {
  margin-bottom: 20px;
}
</style>
