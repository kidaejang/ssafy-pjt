
<template>
  <section class="post-detail-page">
    <RouterLink
      :to="{ name: 'PostsList' }"
      class="back-link"
    >
      ← 게시글 목록으로 돌아가기
    </RouterLink>

    <!-- 게시글이 없는 경우 -->
    <p v-if="!post" class="empty-message">
      게시글을 찾을 수 없습니다.
    </p>

    <template v-else>
      <!-- 게시글 상세 정보 -->
      <article class="post-detail">
        <div class="post-header">
          <span class="category">거래 이야기</span>
          <span class="post-date">
            {{ formatDate(post.createdAt) }}
          </span>
        </div>

        <h1>{{ post.title }}</h1>

        <div class="post-content">
          {{ post.content }}
        </div>

        <!-- 참조 부동산 정보 -->
        <div v-if="item" class="reference-section">
          <h2>참조 거래 정보</h2>

          <RouterLink
            :to="{
              name: 'ItemDetail',
              params: { itemId: item.id }
            }"
            class="item-link"
          >
            <ItemCard :item="item" />

            <span class="detail-link">
              거래 상세 보기 →
            </span>
          </RouterLink>
        </div>
      </article>

      <!-- 댓글 영역 -->
      <section class="comments-section">
        <h2>댓글 {{ comments.length }}</h2>

        <!-- 댓글 목록 -->
        <div v-if="comments.length > 0">
          <div
            v-for="comment in comments"
            :key="comment.id"
            class="comment"
          >
            <div class="comment-header">
              <strong>익명</strong>

              <span>
                {{ formatDate(comment.createdAt) }}
              </span>
            </div>

            <p>{{ comment.content }}</p>
          </div>
        </div>

        <p v-else class="no-comments">
          아직 작성된 댓글이 없습니다.
        </p>

        <!-- 댓글 작성 -->
        <CommentForm @add="addComment" />
      </section>
    </template>
  </section>
</template>

<script setup>
import { computed } from 'vue'
import { RouterLink, useRoute } from 'vue-router'
import CommentForm from '@/components/comments/CommentForm.vue'
import ItemCard from '@/components/items/ItemCard.vue'

// 상태는 props로 받고, 댓글 작성은 emit으로 App에 알린다.
const props = defineProps({
  items: { type: Array, required: true },
  posts: { type: Array, required: true },
})

const emit = defineEmits(['add-comment'])
const route = useRoute()

// URL의 postId와 일치하는 게시글 찾기
const post = computed(() => {
  return props.posts.find((post) => {
    return String(post.id) === route.params.postId
  })
})

// 게시글이 참조하는 부동산 찾기
const item = computed(() => {
  if (!post.value) return undefined

  return props.items.find((item) => {
    return String(item.id) === String(post.value.itemId)
  })
})

// 현재 게시글의 댓글 목록
const comments = computed(() => {
  return post.value?.comments ?? []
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

// 댓글을 App에 전달
const addComment = (content) => {
  if (!post.value || !content.trim()) return

  emit('add-comment', {
    postId: post.value.id,
    content: content.trim(),
  })
}
</script>

<style scoped>
.post-detail-page {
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

.post-detail {
  padding: 36px;
  border: 1px solid #dfe7e3;
  border-radius: 16px;
  background-color: #ffffff;
}

.post-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 12px;
}

.category {
  padding: 8px 12px;
  background-color: #f0f5f3;
  color: #234d40;
  border-radius: 6px;
  font-size: 13px;
  font-weight: 600;
}

.post-date {
  color: #687971;
  font-size: 13px;
}

h1 {
  margin: 28px 0;
  color: #183b36;
  font-size: 32px;
  overflow-wrap: anywhere;
}

.post-content {
  min-height: 120px;
  padding: 28px 0;
  border-top: 1px solid #dfe7e3;
  color: #374151;
  font-size: 16px;
  line-height: 1.9;
  white-space: pre-wrap;
  overflow-wrap: anywhere;
}

.reference-section {
  padding-top: 24px;
  border-top: 1px solid #dfe7e3;
}

h2 {
  color: #183b36;
  font-size: 20px;
  margin-bottom: 20px;
}

.item-link {
  display: block;
  color: inherit;
  text-decoration: none;
}

.detail-link {
  display: block;
  margin-top: 12px;
  color: #234d40;
  font-size: 14px;
  font-weight: 600;
  text-align: right;
}

.comments-section {
  margin-top: 24px;
  padding: 32px;
  border: 1px solid #dfe7e3;
  border-radius: 12px;
  background-color: #ffffff;
}

.comment {
  padding: 20px 0;
  border-bottom: 1px solid #dfe7e3;
}

.comment-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
}

.comment-header strong {
  color: #183b36;
  font-size: 14px;
}

.comment-header span {
  color: #687971;
  font-size: 12px;
}

.comment p {
  margin: 16px 0 0;
  color: #374151;
  font-size: 14px;
  line-height: 1.7;
  white-space: pre-wrap;
  overflow-wrap: anywhere;
}

.no-comments {
  padding: 24px;
  background-color: #f8faf9;
  border-radius: 8px;
  color: #687971;
  font-size: 14px;
  text-align: center;
}

.empty-message {
  padding: 80px 20px;
  border: 1px dashed #dfe7e3;
  border-radius: 12px;
  color: #687971;
  text-align: center;
}

@media (max-width: 600px) {
  .post-detail,
  .comments-section {
    padding: 20px;
  }

  h1 {
    font-size: 24px;
  }
}
</style>
