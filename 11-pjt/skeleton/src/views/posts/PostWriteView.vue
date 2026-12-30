
<template>
  <section class="write-page">
    <!-- 항목이 없는 경우 -->
    <p v-if="!item" class="empty-message">
      항목을 찾을 수 없습니다.

      <RouterLink :to="{ name: 'ItemsList' }">
        목록으로 돌아가기
      </RouterLink>
    </p>

    <template v-else>
      <RouterLink
        :to="{ name: 'ItemDetail', params: { itemId: item.id } }"
        class="back-link"
      >
        ← 거래 상세로 돌아가기
      </RouterLink>

      <div class="page-header">
        <h1>게시글 작성</h1>
        <p>부동산 거래에 대한 정보와 의견을 공유해 보세요.</p>
      </div>

      <!-- 참조할 부동산 정보 -->
      <div class="reference-section">
        <h2>참조 거래 정보</h2>

        <ItemCard :item="item" />
      </div>

      <!-- 게시글 작성 폼 -->
      <PostForm @submit="createPost" />
    </template>
  </section>
</template>

<script setup>
import { computed } from 'vue'
import { RouterLink, useRoute, useRouter } from 'vue-router'
import ItemCard from '@/components/items/ItemCard.vue'
import PostForm from '@/components/posts/PostForm.vue'

// 상태는 props로 받고, 게시글 저장은 emit으로 App에 알린다.
const props = defineProps({
  items: { type: Array, required: true },
  posts: { type: Array, required: true },
})

const emit = defineEmits(['create-post'])

const route = useRoute()
const router = useRouter()

// URL의 itemId와 일치하는 부동산 찾기
const item = computed(() => {
  return props.items.find((item) => {
    return String(item.id) === route.params.itemId
  })
})

// 작성한 게시글을 App에 전달
const createPost = (formData) => {
  if (!item.value) return

  const post = {
    id: crypto.randomUUID(),
    itemId: item.value.id,
    title: formData.title,
    content: formData.content,
    createdAt: new Date().toISOString(),
    comments: [],
  }

  emit('create-post', post)

  // 게시글 등록 후 전체 게시글 목록으로 이동
  router.push({ name: 'PostsList' })
}
</script>

<style scoped>
.write-page {
  max-width: 900px;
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

.reference-section {
  margin-bottom: 32px;
}

.reference-section h2 {
  color: #183b36;
  font-size: 20px;
  margin-bottom: 16px;
}

.empty-message {
  padding: 80px 20px;
  border: 1px dashed #dfe7e3;
  border-radius: 12px;
  color: #687971;
  text-align: center;
}

.empty-message a {
  color: #234d40;
}
</style>
