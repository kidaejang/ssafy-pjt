<template>
  <nav class="navbar">
    <RouterLink class="logo" :to="{ name: 'Landing' }">ZIP Insight</RouterLink>
    <div class="nav-menu">
      <RouterLink  :to="{ name: 'ItemsList' }">거래 정보</RouterLink>
      <RouterLink :to="{ name: 'Insights' }">시장 분석</RouterLink>
      <RouterLink :to="{ name: 'PostsList' }">커뮤니티</RouterLink>
    </div>
  </nav>
</template>

<script setup>
// 서비스 이름과 메뉴 이름은 고른 데이터셋에 맞게 바꾼다.
import { RouterLink } from 'vue-router'
</script>

<style scoped>
.navbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 20px 40px;
  background-color: #ffffff;
  border-bottom: 1px solid #e5e7eb;
}

.logo {
  font-size: 24px;
  font-weight: 800;
  color: #234d40;
  text-decoration: none;
}

.nav-menu {
  display: flex;
  gap: 28px;
}

.nav-menu a {
  color: #4b5563;
  font-size: 15px;
  font-weight: 500;
  text-decoration: none;
}

.nav-menu a:hover,
.nav-menu a.router-link-active {
  color: #234d40;
}
</style>