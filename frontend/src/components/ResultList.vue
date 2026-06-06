<template>
  <div class="result-list">
    <ResultCard
      v-for="result in results"
      :key="result.image_id"
      :result="result"
      @compare="$emit('compare', result)"
    />
  </div>
</template>

<script setup>
import ResultCard from './ResultCard.vue'

defineProps({
  results: { type: Array, required: true },
  queryFile: { type: Object, default: null },
})
defineEmits(['compare'])
</script>

<style scoped>
.result-list {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: 16px;
}
</style>
