<template>
  <section class="detail-page">
    <RouterLink :to="{ name: 'ItemsList' }" class="back-link">
      ← 거래 목록으로 돌아가기
    </RouterLink>

    <p v-if="!item" class="empty-message">
      항목을 찾을 수 없습니다.
    </p>

    <!-- 부동산 상세 정보 -->
    <template v-else>
      <div class="detail-card">
        <div class="detail-header">
          <span class="category">{{ item.property_type }}</span>
          <span class="year">{{ item.transaction_year }}년 거래</span>
        </div>

        <h1>{{ item.location_simple }}</h1>
        <p class="address">{{ item.location }}</p>

        <div class="price-box">
          <span>거래 가격</span>
          <p>{{ formatPrice(item.price_krw) }}</p>
        </div>

        <h2>상세 거래 정보</h2>

        <div class="info-grid">
          <div class="info-item">
            <span>부동산 유형</span>
            <strong>{{ item.property_type }}</strong>
          </div>

          <div class="info-item">
            <span>거래 면적</span>
            <strong>{{ item.area_sq_meters?.toLocaleString() }}㎡</strong>
          </div>

          <div v-if="item.property_type !== '토지'" class="info-item">
            <span>건축 연도</span>
            <strong>{{ item.construction_year }}년</strong>
          </div>

          <div class="info-item">
            <span>거래 연도</span>
            <strong>{{ item.transaction_year }}년</strong>
          </div>

          <div v-if="item.property_type !== '토지'" class="info-item">
            <span>거래 당시 건물 연식</span>
            <strong>{{ item.building_age_at_transaction }}년</strong>
          </div>

          <div class="info-item">
            <span>시장 성장률</span>
            <strong>{{ item.market_growth_rate }}%</strong>
          </div>

          <div class="info-item">
            <span>㎡당 거래 가격</span>
            <strong>{{ item.pricePerSqm?.toLocaleString() }}만원</strong>
          </div>
        </div>
      </div>

      <!-- 게시글 작성 -->
      <div class="community-box">
        <h2>이 거래에 대한 의견을 남겨보세요.</h2>

        <p>
          부동산 거래 정보에 대한 분석과 생각을 공유할 수 있습니다.
        </p>

        <div class="write-area">
          <RouterLink :to="{ name: 'PostWrite', params: { itemId: item.id } }" class="write-btn">
            게시글 작성하기 →
          </RouterLink>
        </div>
      </div>
    </template>
  </section>
</template>

<script setup>
import { computed } from 'vue'
import { RouterLink, useRoute } from 'vue-router'

const props = defineProps({ items: { type: Array, required: true } })
const route = useRoute()

// URL의 itemId와 일치하는 부동산 찾기
const item = computed(() => {
  return props.items.find((item) => {
    return String(item.id) === route.params.itemId
  })
})

// 거래 가격을 억, 만원 단위로 변환
const formatPrice = (price) => {
  const eok = Math.floor(price / 100000000)
  const man = Math.floor((price % 100000000) / 10000)

  if (eok === 0) {
    return `${man.toLocaleString()}만원`
  }

  if (man === 0) {
    return `${eok}억원`
  }

  return `${eok}억 ${man.toLocaleString()}만원`
}
</script>

<style scoped>
.detail-page {
  max-width: 1000px;
  margin: 0 auto;
  padding: 32px 0;
}

.back-link {
  display: inline-block;
  margin-bottom: 24px;
  color: #234d40;
  font-size: 14px;
  font-weight: 600;
  text-decoration: none;
}

.detail-card {
  padding: 36px;
  border: 1px solid #dfe7e3;
  border-radius: 16px;
  background-color: #ffffff;
}

.detail-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.category {
  padding: 8px 14px;
  background-color: #f0f5f3;
  color: #234d40;
  border-radius: 6px;
  font-size: 14px;
  font-weight: 600;
}

.year {
  color: #687971;
  font-size: 14px;
}

h1 {
  margin: 24px 0 12px;
  color: #183b36;
  font-size: 32px;
}

.address {
  color: #687971;
  font-size: 15px;
}

.price-box {
  margin: 32px 0;
  padding: 28px;
  border-radius: 12px;
  background-color: #f0f5f3;
}

.price-box span {
  color: #687971;
  font-size: 14px;
}

.price-box p {
  margin: 12px 0 0;
  color: #234d40;
  font-size: 36px;
  font-weight: 700;
}

h2 {
  color: #183b36;
  font-size: 22px;
  margin-bottom: 20px;
}

.info-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 16px;
}

.info-item {
  display: flex;
  flex-direction: column;
  gap: 12px;
  padding: 20px;
  background-color: #f8faf9;
  border-radius: 8px;
}

.info-item span {
  color: #687971;
  font-size: 13px;
}

.info-item strong {
  color: #183b36;
  font-size: 17px;
}

.community-box {
  margin-top: 24px;
  padding: 28px;
  border: 1px solid #dfe7e3;
  border-radius: 12px;
}

.community-box p {
  color: #687971;
  font-size: 14px;
  line-height: 1.7;
}

.write-area {
  display: flex;
  justify-content: flex-end;
  margin-top: 24px;
}

.write-btn {
  padding: 14px 22px;
  background-color: #234d40;
  color: #ffffff;
  border-radius: 8px;
  font-size: 14px;
  font-weight: 600;
  text-decoration: none;
}

.write-btn:hover {
  background-color: #183b36;
}

.empty-message {
  padding: 80px 20px;
  border: 1px dashed #dfe7e3;
  border-radius: 12px;
  color: #687971;
  text-align: center;
}

@media (max-width: 600px) {
  .detail-card {
    padding: 20px;
  }

  .info-grid {
    grid-template-columns: 1fr;
  }

  .price-box p {
    font-size: 28px;
  }
}
</style>
