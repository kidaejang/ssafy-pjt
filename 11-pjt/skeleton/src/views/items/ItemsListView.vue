
<template>
  <section class="items-page">
    <div class="page-header">
      <h1>부동산 거래 정보</h1>
      <p>다양한 유형의 부동산 거래 정보를 확인하세요.</p>
    </div>

    <!-- F1106: 분류별 필터링 -->
    <div class="category-list">
      <button
        v-for="category in categories"
        :key="category"
        :class="{ active: selectedCategory === category }"
        @click="selectCategory(category)"
      >
        {{ category }}
      </button>
    </div>

    <p class="total-count">
      {{ selectedCategory }} {{ filteredItems.length.toLocaleString() }}건
    </p>

    <!-- F1105: 부동산 목록 -->
    <div v-if="paginatedItems.length > 0" class="item-grid">
      <RouterLink
        v-for="item in paginatedItems"
        :key="item.id"
        :to="{ name: 'ItemDetail', params: { itemId: item.id } }"
        class="item-link"
      >
        <ItemCard :item="item" />
      </RouterLink>
    </div>

    <div v-else class="empty-message">
      표시할 거래 정보가 없습니다.
    </div>

    <!-- 페이지네이션 -->
    <div v-if="totalPages > 0" class="pagination">
      <button
        :disabled="currentPage === 1"
        @click="currentPage--"
      >
        이전
      </button>

      <span>{{ currentPage }} / {{ totalPages }}</span>

      <button
        :disabled="currentPage === totalPages"
        @click="currentPage++"
      >
        다음
      </button>
    </div>
  </section>
</template>

<script setup>
import { ref, computed } from 'vue'
import { RouterLink } from 'vue-router'
import ItemCard from '@/components/items/ItemCard.vue'

// App 이 내려 주는 항목 데이터
const props = defineProps({ items: { type: Array, required: true } })

// 선택한 분류
const selectedCategory = ref('전체')

// 현재 페이지
const currentPage = ref(1)

// 한 페이지에 보여 줄 항목 수
const pageSize = 12

// 데이터에서 분류 목록 추출
const categories = computed(() => {
  const result = ['전체']

  for (const item of props.items) {
    if (item.property_type && !result.includes(item.property_type)) {
      result.push(item.property_type)
    }
  }

  return result
})

// 분류별 필터링
const filteredItems = computed(() => {
  if (selectedCategory.value === '전체') {
    return props.items
  }

  return props.items.filter((item) => {
    return item.property_type === selectedCategory.value
  })
})

// 전체 페이지 수
const totalPages = computed(() => {
  return Math.ceil(filteredItems.value.length / pageSize)
})

// 현재 페이지에 보여 줄 항목
const paginatedItems = computed(() => {
  const start = (currentPage.value - 1) * pageSize
  const end = start + pageSize

  return filteredItems.value.slice(start, end)
})

// 분류 변경
const selectCategory = (category) => {
  selectedCategory.value = category
  currentPage.value = 1
}
</script>

<style scoped>
.items-page {
  max-width: 1400px;
  margin: 0 auto;
  padding: 24px 0;
}

.page-header {
  margin-bottom: 32px;
}

.page-header h1 {
  color: #183b36;
  font-size: 32px;
  margin-bottom: 12px;
}

.page-header p {
  color: #687971;
  font-size: 15px;
}

.category-list {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  margin-bottom: 28px;
}

.category-list button {
  padding: 10px 18px;
  border: 1px solid #dfe7e3;
  border-radius: 8px;
  background-color: #ffffff;
  color: #234d40;
  cursor: pointer;
  font-size: 14px;
}

.category-list button:hover {
  background-color: #f0f5f3;
}

.category-list button.active {
  background-color: #234d40;
  border-color: #234d40;
  color: #ffffff;
}

.total-count {
  color: #687971;
  font-size: 14px;
  margin-bottom: 20px;
}

.item-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 20px;
}

.item-link {
  color: inherit;
  text-decoration: none;
}

.empty-message {
  padding: 80px 20px;
  border: 1px dashed #dfe7e3;
  border-radius: 12px;
  color: #687971;
  text-align: center;
}

.pagination {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 20px;
  margin: 40px 0;
}

.pagination button {
  padding: 10px 20px;
  border: 1px solid #234d40;
  border-radius: 8px;
  background-color: #ffffff;
  color: #234d40;
  cursor: pointer;
}

.pagination button:disabled {
  border-color: #e5e7eb;
  color: #b0b8b4;
  cursor: not-allowed;
}

.pagination span {
  color: #234d40;
  font-size: 14px;
  font-weight: 600;
}

@media (max-width: 1000px) {
  .item-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}

@media (max-width: 600px) {
  .item-grid {
    grid-template-columns: 1fr;
  }
}
</style>
