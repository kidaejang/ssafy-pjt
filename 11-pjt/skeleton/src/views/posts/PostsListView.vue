
<template>
  <section class="posts-page">
    <div class="page-header">
      <h1>부동산 커뮤니티</h1>
      <p>부동산 거래에 대한 다양한 정보와 의견을 공유하세요.</p>
    </div>

    <!-- 전체 게시글 수 -->
    <p class="total-count">
      전체 게시글 {{ posts.length.toLocaleString() }}건
    </p>

    <!-- 게시글 목록 -->
    <div v-if="posts.length > 0" class="post-list">
      <RouterLink
        v-for="post in posts"
        :key="post.id"
        :to="{ name: 'PostDetail', params: { postId: post.id } }"
        class="post-card"
      >
        <div class="post-header">
          <span class="post-category">거래 이야기</span>
          <span class="post-date">
            {{ formatDate(post.createdAt) }}
          </span>
        </div>

        <h2>{{ post.title }}</h2>

        <p class="post-content">{{ post.content }}</p>

        <div class="post-footer">
          <span>댓글 {{ post.comments?.length ?? 0 }}개</span>
          <span class="detail-link">자세히 보기 →</span>
        </div>
      </RouterLink>
    </div>

    <!-- 게시글이 없는 경우 -->
    <div v-else class="empty-message">
      <h3>아직 작성된 게시글이 없습니다.</h3>
      <p>부동산 거래 정보를 둘러보고 첫 번째 의견을 남겨보세요.</p>

      <RouterLink
        :to="{ name: 'ItemsList' }"
        class="browse-btn"
      >
        거래 정보 둘러보기
      </RouterLink>
    </div>
  </section>
</template>

<script setup>
import { RouterLink } from 'vue-router'

// App 이 내려 주는 게시글
const props = defineProps({
  posts: { type: Array, required: true },
})

// 작성 일시 변환
const formatDate = (date) => {
  return new Date(date).toLocaleString('ko-KR', {
    year: 'numeric',
    month: 'numeric',
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
  })
}
</script>

<style scoped>
.posts-page {
  max-width: 1000px;
  margin: 0 auto;
  padding: 32px 0;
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

.total-count {
  color: #687971;
  font-size: 14px;
  margin-bottom: 20px;
}

.post-list {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.post-card {
  display: block;
  padding: 28px;
  border: 1px solid #dfe7e3;
  border-radius: 12px;
  background-color: #ffffff;
  color: inherit;
  text-decoration: none;
  transition: 0.2s;
}

.post-card:hover {
  border-color: #234d40;
  background-color: #f8faf9;
}

.post-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
}

.post-category {
  padding: 6px 10px;
  background-color: #f0f5f3;
  color: #234d40;
  border-radius: 6px;
  font-size: 13px;
  font-weight: 600;
}

.post-date {
  color: #687971;
  font-size: 12px;
}

.post-card h2 {
  margin: 20px 0 12px;
  color: #183b36;
  font-size: 22px;
  overflow-wrap: anywhere;
}

.post-content {
  color: #687971;
  font-size: 14px;
  line-height: 1.7;
  white-space: pre-wrap;
  overflow-wrap: anywhere;

  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  line-clamp: 2;
  overflow: hidden;
}

.post-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding-top: 16px;
  margin-top: 24px;
  border-top: 1px solid #dfe7e3;
  color: #687971;
  font-size: 13px;
}

.detail-link {
  color: #234d40;
  font-weight: 600;
}

.empty-message {
  padding: 80px 20px;
  border: 1px dashed #dfe7e3;
  border-radius: 12px;
  text-align: center;
}

.empty-message h3 {
  color: #183b36;
  font-size: 20px;
}

.empty-message p {
  color: #687971;
  font-size: 14px;
  line-height: 1.7;
}

.browse-btn {
  display: inline-block;
  margin-top: 20px;
  padding: 14px 22px;
  background-color: #234d40;
  color: #ffffff;
  border-radius: 8px;
  text-decoration: none;
  font-size: 14px;
  font-weight: 600;
}

@media (max-width: 600px) {
  .post-card {
    padding: 20px;
  }

  .post-card h2 {
    font-size: 18px;
  }
}
</style>
