<template>
  <div>
    <h1>Book Recommendations</h1>
    <div v-if="!userId">
      <button @click="mockLogin">Mock Login (Create User ID)</button>
    </div>
    <div v-else>
      <p>Logged in as: {{ userId }}</p>
      <button @click="fetchRecommendations">Refresh Recommendations</button>
      
      <div style="display: flex; gap: 10px; margin-top: 20px; flex-wrap: wrap;">
        <div v-for="book in books" :key="book.id" style="border: 1px solid #ccc; padding: 10px; width: 200px;">
          <h3>{{ book.title }}</h3>
          <p>{{ book.author }}</p>
          <button @click="recordAction(book.id, 'view', 1.0)">View</button>
          <button @click="recordAction(book.id, 'favor', 3.0)">Like</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { api } from '../api'

const userId = ref(localStorage.getItem('user_id') || '')
const books = ref([])

const mockLogin = () => {
  const id = crypto.randomUUID()
  localStorage.setItem('user_id', id)
  userId.value = id
  fetchRecommendations()
}

const fetchRecommendations = async () => {
  try {
    const res = await api.get(`/recommendations?user_id=${userId.value}`)
    books.value = res.data
  } catch (e) {
    console.error(e)
  }
}

const recordAction = async (bookId, actionType, weight) => {
  try {
    await api.post(`/behaviors?user_id=${userId.value}`, {
      book_id: bookId,
      action_type: actionType,
      action_weight: weight
    })
    alert(`${actionType} recorded!`)
  } catch (e) {
    console.error(e)
  }
}

onMounted(() => {
  if (userId.value) fetchRecommendations()
})
</script>