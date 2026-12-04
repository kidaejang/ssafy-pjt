
<template>
  <form class="post-form" @submit.prevent="submitForm">
    <div class="form-group">
      <label for="title">제목</label>

      <input
        id="title"
        v-model="title"
        type="text"
        placeholder="게시글 제목을 입력하세요."
        required
      >
    </div>

    <div class="form-group">
      <label for="content">내용</label>

      <textarea
        id="content"
        v-model="content"
        rows="10"
        placeholder="거래에 대한 생각이나 분석 내용을 작성해 주세요."
        required
      ></textarea>
    </div>

    <div class="form-actions">
      <button
        type="submit"
        class="submit-btn"
        :disabled="!title.trim() || !content.trim()"
      >
        게시글 등록
      </button>
    </div>
  </form>
</template>

<script setup>
import { ref } from 'vue'

// 게시글 입력 폼.
// 입력값은 부모(PostWriteView)로, 저장은 App이 한다.
const emit = defineEmits(['submit'])

const title = ref('')
const content = ref('')

const submitForm = () => {
  if (!title.value.trim() || !content.value.trim()) {
    return
  }

  emit('submit', {
    title: title.value.trim(),
    content: content.value.trim(),
  })
}
</script>

<style scoped>
.post-form {
  padding: 32px;
  border: 1px solid #dfe7e3;
  border-radius: 12px;
  background-color: #ffffff;
}

.form-group {
  display: flex;
  flex-direction: column;
  gap: 12px;
  margin-bottom: 24px;
}

.form-group label {
  color: #183b36;
  font-size: 15px;
  font-weight: 600;
}

.form-group input,
.form-group textarea {
  width: 100%;
  box-sizing: border-box;
  padding: 14px 16px;
  border: 1px solid #dfe7e3;
  border-radius: 8px;
  font-size: 14px;
  font-family: inherit;
  color: #183b36;
}

.form-group input:focus,
.form-group textarea:focus {
  outline: none;
  border-color: #234d40;
}

.form-group textarea {
  resize: vertical;
  line-height: 1.7;
}

.form-actions {
  display: flex;
  justify-content: flex-end;
}

.submit-btn {
  padding: 14px 24px;
  border: none;
  border-radius: 8px;
  background-color: #234d40;
  color: #ffffff;
  font-size: 14px;
  font-weight: 600;
  cursor: pointer;
}

.submit-btn:hover {
  background-color: #183b36;
}

.submit-btn:disabled {
  background-color: #b0b8b4;
  cursor: not-allowed;
}
</style>
