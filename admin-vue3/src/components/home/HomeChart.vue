<template>
  <div ref="chartRef" class="home-chart"></div>
</template>

<script setup>
import { computed, onBeforeUnmount, ref, watch } from 'vue'

const chartRef = ref(null)
const chartInstance = ref(null)
let resizeHandler = null
let echartsModule = null

const props = defineProps({
  categories: {
    type: Array,
    default: () => []
  },
  series: {
    type: Array,
    default: () => []
  }
})

const palette = ['#5b8ff9', '#5ad8a6', '#f6bd16', '#e8684a', '#6dc8ec']

const normalizedSeries = computed(() =>
  (props.series || []).map((item, index) => ({
    name: item.name,
    type: item.type || 'line',
    smooth: true,
    symbol: 'circle',
    symbolSize: 8,
    showSymbol: false,
    emphasis: {
      focus: 'series'
    },
    lineStyle: {
      width: 3,
      color: item.color || palette[index % palette.length]
    },
    areaStyle: item.area
      ? {
          opacity: 0.12,
          color: item.color || palette[index % palette.length]
        }
      : undefined,
    itemStyle: {
      color: item.color || palette[index % palette.length]
    },
    data: item.data || []
  }))
)

const buildOption = () => ({
  tooltip: {
    trigger: 'axis',
    backgroundColor: 'rgba(17, 24, 39, 0.92)',
    borderWidth: 0,
    textStyle: {
      color: '#f8fafc'
    }
  },
  legend: {
    top: 0,
    itemWidth: 10,
    itemHeight: 10,
    textStyle: {
      color: '#526071',
      fontSize: 12
    }
  },
  grid: {
    top: 52,
    left: 16,
    right: 20,
    bottom: 12,
    containLabel: true
  },
  xAxis: {
    type: 'category',
    boundaryGap: false,
    data: props.categories,
    axisTick: {
      show: false
    },
    axisLine: {
      lineStyle: {
        color: '#d8e1ea'
      }
    },
    axisLabel: {
      color: '#7a8899'
    }
  },
  yAxis: {
    type: 'value',
    splitNumber: 4,
    axisTick: {
      show: false
    },
    axisLine: {
      show: false
    },
    splitLine: {
      lineStyle: {
        color: '#edf2f7'
      }
    },
    axisLabel: {
      color: '#7a8899'
    }
  },
  series: normalizedSeries.value
})

const ensureChart = async () => {
  if (!chartRef.value) {
    return null
  }

  if (!echartsModule) {
    echartsModule = await import('echarts')
  }

  if (!chartInstance.value) {
    chartInstance.value = echartsModule.init(chartRef.value)
  }

  return chartInstance.value
}

const renderChart = async () => {
  const chart = await ensureChart()
  if (!chart) {
    return
  }

  chart.setOption(buildOption(), true)

  if (!resizeHandler) {
    resizeHandler = () => {
      chartInstance.value?.resize()
    }
    window.addEventListener('resize', resizeHandler)
  }
}

watch(
  () => [props.categories, props.series],
  () => {
    renderChart()
  },
  { deep: true, immediate: true }
)

onBeforeUnmount(() => {
  if (resizeHandler) {
    window.removeEventListener('resize', resizeHandler)
  }
  chartInstance.value?.dispose()
  chartInstance.value = null
})
</script>

<style lang="scss" scoped>
.home-chart {
  width: 100%;
  height: 340px;
}
</style>
