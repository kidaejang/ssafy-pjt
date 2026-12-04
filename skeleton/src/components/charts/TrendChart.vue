<template>
  <div>
    <h2>연도별 가격 추이</h2>
    <EChart :option="option" />
  </div>
</template>

<script setup>
// 시간 흐름에 따른 추이 (ECharts)
import { computed } from 'vue'
import EChart from './EChart.vue'
import { groupBy, mean, median } from './aggregate'

const props = defineProps({ items: { type: Array, required: true } })

// 연도별 통계
const stats = computed(() => {
  const groups = groupBy(props.items, 'transaction_year')

  return Object.entries(groups)
    .map(([year, list]) => {
      const values = list.map((item) => item.pricePerSqm)
      return {
        year: Number(year),
        median:median(values),
        mean:mean(values),
        count: list.length
      }
    })
    .sort((a, b) => a.year - b.year)
})


const option = computed(() => ({
  title: { text: '연도별 ㎡당 거래가격 추이 (만원/㎡)'},
  tooltip: { trigger: 'axis'},
  legend: { top: 30},
  xAxis: {
    type: 'category',
    data: stats.value.map((stat) => stat.year),
  },
  yAxis: { type: 'value', name: '만원/㎡'},
  series: [
    { name: '중앙값', type: 'line', data: stats.value.map((stat) => stat.median)},
    { name: '평균', type: 'line', data: stats.value.map((stat) => stat.mean)}
  ],
}))
</script>
