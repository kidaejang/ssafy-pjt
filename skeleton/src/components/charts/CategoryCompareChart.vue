<template>
  <div>
    <h2>시/도별 가격 비교</h2>
    <Bar :data="data" :options="options" />
  </div>
</template>

<script setup>
// 분류별 비교 (Chart.js)
import { computed } from 'vue'
import { Bar } from 'vue-chartjs'
import './chartjs'
import { groupBy, mean, median } from './aggregate'
import { plugins } from 'chart.js';

const props = defineProps({ items: { type: Array, required: true } })

// 시/도별 통계 
const stats = computed(() => {
  const groups = groupBy(props.items, 'province')

  return Object.entries(groups)
    .map(([province, list]) => {
      const values = list.map((item) => item.pricePerSqm)
      return {
        province,
        median: median(values),
        mean: mean(values),
        count: list.length
      }
    })
    .sort((a, b) => b.median - a.median)
})


const data = computed(() => ({
  labels: stats.value.map((stat) => stat.province),
  datasets: [
    { label: '중앙값', data: stats.value.map((stat) => stat.median) },
    { label: '평균', data: stats.value.map((stat) => stat.mean) },
  ],
}))

const options = computed(() => ({
  indexAxis: 'y',
  response: true,
  plugins: {
    title: { display: true, text: '시/도별 ㎡당 거래가격 (만원/㎡)'}
  },
}))
</script>

