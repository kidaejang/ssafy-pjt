<template>
  <section class="landing">
    <div class="hero">
      <span class="hero-label">REAL ESTATE DATA PLATFORM</span>

      <h1>집을 보다,<br>시장을 읽다.</h1>

      <p>
        부동산 거래 정보부터 시장 흐름까지<br>ZIP.DoO에서 데이터로 부동산을 이해하세요.
      </p>

      <div class="hero-buttons">
        <RouterLink class="primary-btn" :to="{ name: 'ItemsList' }">거래 정보 둘러보기</RouterLink>
        <RouterLink class="secondary-btn" :to="{ name: 'Insights' }">시장 분석 보기</RouterLink>
      </div>
    </div>

    <div class="services">
      <h2>ZIP.DoO의 주요 서비스</h2>

      <div class="service-grid">
        <RouterLink :to="{ name: 'ItemsList' }" class="service-card">
          <span class="service-number">01</span>
          <h3>거래 정보</h3>
          <p>다양한 유형의 부동산 거래 정보를 확인하세요.</p>
          <span class="service-link">자세히 보기 →</span>
        </RouterLink>
        <RouterLink :to="{ name: 'Insights' }" class="service-card">
          <span class="service-number">02</span>
          <h3>시장 분석</h3>
          <p>시각화된 데이터를 통해 부동산 시장의 흐름을 파악하세요.</p>
          <span class="service-link">자세히 보기 →</span>
        </RouterLink>
        <RouterLink :to="{ name: 'PostsList' }" class="service-card">
          <span class="service-number">03</span>
          <h3>커뮤니티</h3>
          <p>부동산에 대한 다양한 정보와 의견을 공유하세요.</p>
          <span class="service-link">자세히 보기 →</span>
        </RouterLink>
      </div>
    </div>

    <footer class="footer">
      ZIP.DoO · SSAFY 11-pjt
      <p>본 서비스는 교육용 데이터셋을 기반으로 제작되었습니다.</p>
    </footer>
  </section>
</template>

<script setup>
import { RouterLink } from 'vue-router';

// App 이 내려 주는 상태
defineProps({
  items: { type: Array, required: true },
  posts: { type: Array, required: true },
})
</script>

<style scoped>
.hero {
  padding: 80px 48px;
  background-color: linear-gradient(
    120deg,
    #f0f5f3 0%,
    #e1ebe6 100%
  );
  border-radius: 20px;
  margin-top: 16px;
}

.hero-label {
  color: #53796d;
  font-size: 13px;
  font-weight: 600;
  letter-spacing: 2px;
}

.hero h1 {
  font-size: 52px;
  font-weight: 800;
  line-height: 1.25;
  color: #183b36;
  margin: 20px 0;
  letter-spacing: -2.5px;
}

.hero p {
  color: #60736d;
  font-size: 17px;
  line-height: 1.8;
}

.hero-buttons {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
  margin-top: 32px;
}

.primary-btn,
.secondary-btn {
  padding: 14px 22px;
  border-radius: 8px;
  font-size: 14px;
  font-weight: 600;
  text-decoration: none;
}

.primary-btn {
  background-color: #234d40;
  color: white;
}

.secondary-btn {
  border: 1px solid #234d40;
  color: #234d40;
}

.primary-btn:hover {
  background-color: #183b36;
}

.secondary-btn:hover {
  background-color: #e1ebe6;
}

.services {
  padding: 36px 0;
}

.services h2 {
  color: #183b36;
  font-size: 24px;
  margin-bottom: 24px;
}

.service-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 20px;
}

.service-card {
  display: flex;
  flex-direction: column;
  padding: 28px;
  border: 1px solid #dfe7e3;
  border-radius: 12px;
  text-decoration: none;
  color: inherit;
  transition: 0.2s;
}

.service-card:hover {
  border-color: #234d40;
  background-color: #f8faf9;
  transform: translateY(-4px);
}

.service-number {
  color: #8da99e;
  font-size: 14px;
  font-weight: 600;
}

.service-card h3 {
  color: #183b36;
  font-size: 21px;
}

.service-card p {
  color: #687971;
  font-size: 14px;
  line-height: 1.7;
}

.service-link {
  display: block;
  margin-top: auto;
  padding-top: 24px;
  color: #234d40;
  font-size: 14px;
  font-weight: 600;
}

.footer {
  text-align: center;
  padding: 24px 0;
  border-top: 1px solid #e5e7eb;
  color: #6b7280;
  font-size: 13px;
}

.footer p {
  font-size: 12px;
  color: #9ca3af;
}

@media (max-width: 768px) {
  .hero {
    padding: 40px 24px;
  }

  .hero h1 {
    font-size: 32px;
  }

  .service-grid {
    grid-template-columns: 1fr;
  }
}
</style>