<template>
  <div>
    <h2>지역 × 건물 연식별 가격</h2>
    <EChart :option="option" height="520px" />
  </div>
</template>

<script setup>
// 지역과 연식에 따른 가격 관계 (ECharts 히트맵)
import { computed } from 'vue'
import EChart from './EChart.vue'
import { groupBy, median } from './aggregate'

const props = defineProps({ items: { type: Array, required: true } })

const heatmap = computed(() => {
  // 1. 토지 제외 (건물이 없어 연식이 의미 없음)
  const buildings = props.items.filter((item) => item.ageGroup !== null)

  // 2. 축 목록
  const provinces = [...new Set(buildings.map((item) => item.province))].sort()
  const ageGroups = [...new Set(buildings.map((item) => item.ageGroup))].sort((a, b) => a - b)

  // 3. 칸마다 [x, y, 중앙값]
  const data = []
  const byProvince = groupBy(buildings, 'province')

  provinces.forEach((province, y) => {
    const byAge = groupBy(byProvince[province], 'ageGroup')
    ageGroups.forEach((age, x) => {
      const list = byAge[age]
      if (!list) return   // 그 지역에 해당 연식 거래가 없으면 빈칸
      const values = list.map((item) => item.pricePerSqm)
      data.push([x, y, median(values)])
    })
  })

  return { provinces, ageGroups, data }
})

const option = computed(() => {
  const { provinces, ageGroups, data } = heatmap.value
  const maxValue = Math.max(...data.map((cell) => cell[2]), 1)

  return {
    title: { text: '㎡당 거래가격 중앙값 (만원/㎡, 토지 제외)' },
    tooltip: { position: 'top' },
    grid: { top: 50, bottom: 90, left: 60 },
    xAxis: {
      type: 'category',
      data: ageGroups.map((age) => `${age}~${age + 9}년`),
    },
    yAxis: { type: 'category', data: provinces },
    visualMap: {
      min: 0,
      max: Math.min(maxValue, 600),
      calculable: true,
      orient: 'horizontal',
      left: 'center',
      bottom: 10,
    },
    series: [
      {
        type: 'heatmap',
        data,
        label: { show: true },
      },
    ],
  }
})
</script>