<template>
  <div class="comparison-panel">
    <div v-if="mode === 'side'" class="side-by-side">
      <div class="panel-img">
        <div class="img-label">查询图片</div>
        <img :src="querySrc" v-if="querySrc" />
        <el-empty v-else description="无预览" :image-size="60" />
      </div>
      <div class="panel-img">
        <div class="img-label">匹配图片</div>
        <img :src="matchSrc" v-if="matchSrc" />
        <el-empty v-else description="无预览" :image-size="60" />
      </div>
    </div>

    <div v-else class="canvas-container">
      <div v-if="canvasLoading" class="loading-hint">加载中...</div>
      <canvas ref="canvasRef" width="600" height="400"></canvas>
    </div>
  </div>
</template>

<script setup>
import { ref, watch, nextTick } from 'vue'

const props = defineProps({
  querySrc: { type: String, default: '' },
  matchSrc: { type: String, default: '' },
  mode: { type: String, default: 'side' },
})

const canvasRef = ref(null)
const canvasLoading = ref(false)

watch(() => props.mode, () => {
  if (props.mode !== 'side') {
    nextTick(drawCanvas)
  }
})

watch([() => props.querySrc, () => props.matchSrc], () => {
  if (props.mode !== 'side') {
    nextTick(drawCanvas)
  }
})

/**
 * Load an image URL as a bitmap that can safely be drawn on canvas
 * without tainting it. Uses fetch → blob → createImageBitmap to avoid
 * any crossOrigin attribute issues.
 */
async function loadImageSafe(src) {
  if (!src) return null
  try {
    const resp = await fetch(src)
    const blob = await resp.blob()
    return await createImageBitmap(blob)
  } catch (e) {
    // Fallback: try as an Image element without crossOrigin
    return new Promise((resolve) => {
      const img = new Image()
      img.onload = () => resolve(img)
      img.onerror = () => resolve(null)
      img.src = src
    })
  }
}

async function drawCanvas() {
  const canvas = canvasRef.value
  if (!canvas) return

  canvasLoading.value = true
  const ctx = canvas.getContext('2d', { willReadFrequently: true })

  const [bmpA, bmpB] = await Promise.all([
    loadImageSafe(props.querySrc),
    loadImageSafe(props.matchSrc),
  ])

  canvasLoading.value = false

  if (!bmpA && !bmpB) return

  const wA = bmpA ? bmpA.width : 0
  const hA = bmpA ? bmpA.height : 0
  const wB = bmpB ? bmpB.width : 0
  const hB = bmpB ? bmpB.height : 0

  const w = Math.max(wA, wB, 400)
  const h = Math.max(hA, hB, 300)
  canvas.width = w
  canvas.height = h

  if (props.mode === 'overlay') {
    ctx.clearRect(0, 0, w, h)
    if (bmpA) {
      ctx.globalAlpha = 0.5
      ctx.drawImage(bmpA, 0, 0, w, h)
    }
    if (bmpB) {
      ctx.globalAlpha = 0.5
      ctx.drawImage(bmpB, 0, 0, w, h)
    }
    ctx.globalAlpha = 1.0
  } else if (props.mode === 'diff') {
    ctx.clearRect(0, 0, w, h)

    // Draw image A and read pixels
    let dataA = null
    if (bmpA) {
      ctx.drawImage(bmpA, 0, 0, w, h)
      dataA = ctx.getImageData(0, 0, w, h)
    }

    // Draw image B and read pixels
    let dataB = null
    ctx.clearRect(0, 0, w, h)
    if (bmpB) {
      ctx.drawImage(bmpB, 0, 0, w, h)
      dataB = ctx.getImageData(0, 0, w, h)
    }

    if (dataA && dataB) {
      const diff = ctx.createImageData(w, h)
      for (let i = 0; i < dataA.data.length; i += 4) {
        const dr = Math.abs(dataA.data[i] - dataB.data[i])
        const dg = Math.abs(dataA.data[i + 1] - dataB.data[i + 1])
        const db = Math.abs(dataA.data[i + 2] - dataB.data[i + 2])
        const d = (dr + dg + db) / 3
        if (d > 20) {
          diff.data[i] = 255
          diff.data[i + 1] = 50
          diff.data[i + 2] = 100
          diff.data[i + 3] = Math.min(255, d * 4)
        } else {
          // Show original with reduced opacity where no diff
          diff.data[i] = dataA.data[i]
          diff.data[i + 1] = dataA.data[i + 1]
          diff.data[i + 2] = dataA.data[i + 2]
          diff.data[i + 3] = 80
        }
      }
      ctx.putImageData(diff, 0, 0)
    } else if (dataA) {
      ctx.putImageData(dataA, 0, 0)
    }
  }
}
</script>

<style scoped>
.side-by-side {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 16px;
}
.panel-img {
  text-align: center;
}
.panel-img img {
  max-width: 100%;
  max-height: 400px;
  border-radius: 4px;
  border: 1px solid #e4e7ed;
}
.img-label {
  font-size: 13px;
  color: #909399;
  margin-bottom: 8px;
}
.canvas-container {
  text-align: center;
  position: relative;
}
.loading-hint {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  color: #909399;
}
canvas {
  max-width: 100%;
  border: 1px solid #e4e7ed;
  border-radius: 4px;
}
</style>
