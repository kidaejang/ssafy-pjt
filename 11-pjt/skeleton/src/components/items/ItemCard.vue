
<template>
  <div class="item-card">
    <div class="card-header">
      <span class="category">{{ item.property_type }}</span>
      <span class="year">{{ item.transaction_year }}년 거래</span>
    </div>

    <h3>{{ item.location_simple }}</h3>

    <p class="address">{{ item.location }}</p>

    <p class="price">{{ formatPrice(item.price_krw) }}</p>

    <div class="card-info">
      <span>면적 {{ item.area_sq_meters.toLocaleString() }}㎡</span>
      <span>건축 {{ item.construction_year }}년</span>
    </div>
  </div>
</template>

<script setup>
// 항목 하나를 카드로 보여 준다.
// 목록(ItemsListView)과 게시글 작성(PostWriteView)에서 함께 쓴다.
defineProps({ item: { type: Object, required: true } })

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
.item-card {
  height: 100%;
  box-sizing: border-box;
  padding: 24px;
  border: 1px solid #dfe7e3;
  border-radius: 12px;
  background-color: #ffffff;
  transition: 0.2s;
}

.item-card:hover {
  border-color: #234d40;
  background-color: #f8faf9;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.category {
  padding: 6px 10px;
  background-color: #f0f5f3;
  border-radius: 6px;
  color: #234d40;
  font-size: 13px;
  font-weight: 600;
}

.year {
  color: #687971;
  font-size: 12px;
}

h3 {
  margin: 18px 0 8px;
  color: #183b36;
  font-size: 18px;
}

.address {
  color: #687971;
  font-size: 13px;
  line-height: 1.5;
}

.price {
  color: #234d40;
  font-size: 24px;
  font-weight: 700;
  margin: 20px 0;
}

.card-info {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
  padding-top: 16px;
  border-top: 1px solid #dfe7e3;
  color: #687971;
  font-size: 13px;
}
</style>
