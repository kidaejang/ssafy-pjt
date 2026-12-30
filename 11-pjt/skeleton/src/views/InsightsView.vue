<template>
  <section>
    <h1>데이터 시각화 대시보드</h1>

    <div class="filters">
      <label>
        유형
        <select v-model="selectedType">
          <option value="">전체</option>
          <option v-for="type in typeOptions" :key="type" :value="type">{{ type }}</option>
        </select>
      </label>

      <label>
        거래 연도
        <select v-model.number="startYear">
          <option v-for="year in yearOptions" :key="year" :value="year">{{ year }}</option>
        </select>
        ~
        <select v-model.number="endYear">
          <option v-for="year in yearOptions" :key="year" :value="year">{{ year }}</option>
        </select>
      </label>

      <fieldset>
        <legend>지역</legend>
        <label v-for="province in provinceOptions" :key="province">
          <input type="checkbox" :value="province" v-model="selectedProvinces" />
          {{ province }}
        </label>
      </fieldset>

      <button @click="resetFilters">초기화</button>
      <span>{{ filtered.length.toLocaleString() }}건</span>
    </div>

    <CategoryCompareChart :items="filtered" />
    <RelationChart :items="filtered" />
    <TrendChart :items="filtered" />
  </section>
</template>

<script setup>
import { computed, ref } from 'vue'
import CategoryCompareChart from '@/components/charts/CategoryCompareChart.vue'
import RelationChart from '@/components/charts/RelationChart.vue'
import TrendChart from '@/components/charts/TrendChart.vue'

const props = defineProps({ items: { type: Array, required: true } })

// ---- 필터 상태
const selectedType = ref('')       // '' = 전체
const selectedProvinces = ref([])   
const startYear = ref(2014)
const endYear = ref(2025)

// ---- 드롭다운 선택지 (데이터에서 자동으로 뽑기)
const typeOptions = computed(() =>
  [...new Set(props.items.map((item) => item.property_type))].sort(),
)
const provinceOptions = computed(() =>
  [...new Set(props.items.map((item) => item.province))].sort(),
)

const yearOptions = computed(() =>
  [...new Set(props.items.map((item) => item.transaction_year))].sort((a, b) => a - b),
)

// ---- 필터 적용
const filtered = computed(() =>
  props.items.filter((item) => {
    if (selectedType.value && item.property_type !== selectedType.value) return false
    if (selectedProvinces.value.length && !selectedProvinces.value.includes(item.province)) return false
    if (item.transaction_year < startYear.value || item.transaction_year > endYear.value) return false
    return true
  }),
)

function resetFilters() {
  selectedType.value = ''
  selectedProvinces.value = []
  startYear.value = 2014
  endYear.value = 2025
}
</script>