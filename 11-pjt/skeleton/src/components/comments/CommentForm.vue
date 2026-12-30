
<template>
  <form class="comment-form" @submit.prevent="submitComment">
    <textarea
      v-model="content"
      rows="4"
      placeholder="댓글을 입력하세요."
      required
    ></textarea>

    <div class="form-actions">
      <button
        type="submit"
        class="submit-btn"
        :disabled="!content.trim()"
      >
        댓글 등록
      </button>
    </div>
  </form>
</template>

<script setup>
import { ref } from 'vue'

// 댓글 작성 폼.
// 저장은 App이 하므로 작성한 댓글을 이벤트로 넘긴다.
const emit = defineEmits(['add'])

const content = ref('')

const submitComment = () => {
  if (!content.value.trim()) {
    return
  }

  emit('add', content.value.trim())

  // 등록 후 입력란 초기화
  content.value = ''
}
</script>

<style scoped>
.comment-form {
  margin-top: 24px;
}

.comment-form textarea {
  width: 100%;
  box-sizing: border-box;
  padding: 14px 16px;
  border: 1px solid #dfe7e3;
  border-radius: 8px;
  font-size: 14px;
  font-family: inherit;
  color: #183b36;
  line-height: 1.7;
  resize: vertical;
}

.comment-form textarea:focus {
  outline: none;
  border-color: #234d40;
}

.form-actions {
  display: flex;
  justify-content: flex-end;
  margin-top: 12px;
}

.submit-btn {
  padding: 12px 22px;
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
