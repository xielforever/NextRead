<template>
  <div class="app-container">
    <!-- Login Overlay -->
    <transition name="fade">
      <div v-if="!userId" class="hero-overlay">
        <div class="hero-content">
          <h1 class="brand-title">Lumina</h1>
          <p class="brand-subtitle">Curated reading for the curious mind.</p>
          <button class="primary-btn" @click="mockLogin">
            Enter Library
          </button>
        </div>
      </div>
    </transition>

    <!-- Main Application -->
    <div v-if="userId" class="main-layout">
      <!-- Navigation -->
      <nav class="top-nav">
        <div class="nav-brand">Lumina</div>
        <div class="nav-actions">
          <button class="icon-btn" @click="fetchRecommendations" title="Refresh">
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21.5 2v6h-6M21.34 15.57a10 10 0 1 1-.59-10.42l5.67 5.67"/></svg>
          </button>
          <div class="user-avatar">{{ userId.substring(0, 2).toUpperCase() }}</div>
        </div>
      </nav>

      <!-- Hero Section for the first recommended book -->
      <section v-if="featuredBook" class="featured-section">
        <div class="featured-bg" :style="{ backgroundImage: `url('https://images.unsplash.com/photo-1544716278-ca5e3f4abd8c?auto=format&fit=crop&q=80&w=2000&ixlib=rb-4.0.3')` }"></div>
        <div class="featured-overlay"></div>
        <div class="featured-content">
          <div class="featured-meta">
            <span class="category-tag">{{ featuredBook.categories }}</span>
            <h2 class="featured-title">{{ featuredBook.title }}</h2>
            <p class="featured-author">By {{ featuredBook.author }}</p>
          </div>
          <div class="featured-actions">
            <button class="action-btn view-btn" @click="recordAction(featuredBook.id, 'view', 1.0)">
              Read Preview
            </button>
            <button class="action-btn like-btn" @click="recordAction(featuredBook.id, 'favor', 3.0)">
              <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M20.84 4.61a5.5 5.5 0 0 0-7.78 0L12 5.67l-1.06-1.06a5.5 5.5 0 0 0-7.78 7.78l1.06 1.06L12 21.23l7.78-7.78 1.06-1.06a5.5 5.5 0 0 0 0-7.78z"/></svg>
              Save
            </button>
          </div>
        </div>
      </section>

      <!-- Horizontal Shelf for the rest of the books -->
      <section class="shelf-section">
        <div class="shelf-header">
          <h3>For You</h3>
          <p class="shelf-desc">Based on your recent interactions</p>
        </div>
        
        <div class="shelf-scroll-container">
          <div class="shelf-track">
            <div 
              v-for="(book, index) in remainingBooks" 
              :key="book.id" 
              class="book-item"
              @mouseenter="hoveredBook = book.id"
              @mouseleave="hoveredBook = null"
            >
              <div class="book-cover" :style="{ backgroundColor: getCoverColor(index) }">
                <div class="book-cover-text">{{ book.title.substring(0, 1) }}</div>
                <div class="book-cover-overlay" :class="{ 'is-active': hoveredBook === book.id }">
                  <button class="quick-action view" @click="recordAction(book.id, 'view', 1.0)" title="View">
                    <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"/><circle cx="12" cy="12" r="3"/></svg>
                  </button>
                  <button class="quick-action like" @click="recordAction(book.id, 'favor', 3.0)" title="Save">
                    <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M20.84 4.61a5.5 5.5 0 0 0-7.78 0L12 5.67l-1.06-1.06a5.5 5.5 0 0 0-7.78 7.78l1.06 1.06L12 21.23l7.78-7.78 1.06-1.06a5.5 5.5 0 0 0 0-7.78z"/></svg>
                  </button>
                </div>
              </div>
              <div class="book-info">
                <h4 class="book-title">{{ book.title }}</h4>
                <p class="book-author">{{ book.author }}</p>
              </div>
            </div>
          </div>
        </div>
      </section>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { api } from '../api'

const userId = ref(localStorage.getItem('user_id') || '')
const books = ref([])
const hoveredBook = ref(null)

const featuredBook = computed(() => books.value.length > 0 ? books.value[0] : null)
const remainingBooks = computed(() => books.value.length > 1 ? books.value.slice(1) : [])

// Generate consistent but varied colors for mock book covers
const getCoverColor = (index) => {
  const colors = ['#1e293b', '#334155', '#475569', '#0f172a', '#1e1b4b', '#312e81'];
  return colors[index % colors.length];
}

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
    // Provide non-intrusive feedback instead of alert
    const btn = document.activeElement;
    if(btn) {
      const originalText = btn.innerHTML;
      btn.innerHTML = '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="20 6 9 17 4 12"></polyline></svg>';
      btn.classList.add('success-state');
      setTimeout(() => {
        btn.innerHTML = originalText;
        btn.classList.remove('success-state');
      }, 1000);
    }
  } catch (e) {
    console.error(e)
  }
}

onMounted(() => {
  if (userId.value) fetchRecommendations()
})
</script>

<style scoped>
/* Base Theme & Typography */
:global(:root) {
  --bg-color: #0f0f11;
  --surface-color: #1a1a1d;
  --text-primary: #ffffff;
  --text-secondary: #a1a1aa;
  --accent-color: #e4e4e7;
  --accent-hover: #ffffff;
}

:global(body) {
  margin: 0;
  padding: 0;
  background-color: var(--bg-color);
  color: var(--text-primary);
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
  -webkit-font-smoothing: antialiased;
}

.app-container {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
}

/* Typography resets */
h1, h2, h3, h4, p {
  margin: 0;
  font-weight: normal;
}

button {
  cursor: pointer;
  border: none;
  background: none;
  font-family: inherit;
  transition: all 0.2s ease;
}

/* Fade Transition */
.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.8s ease;
}
.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}

/* Login Overlay (Hero Poster) */
.hero-overlay {
  position: fixed;
  inset: 0;
  background-image: url('https://images.unsplash.com/photo-1481627834876-b7833e8f5570?auto=format&fit=crop&q=80&w=2000&ixlib=rb-4.0.3');
  background-size: cover;
  background-position: center;
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 100;
}

.hero-overlay::before {
  content: '';
  position: absolute;
  inset: 0;
  background: linear-gradient(to top, rgba(15,15,17,0.9) 0%, rgba(15,15,17,0.3) 100%);
}

.hero-content {
  position: relative;
  z-index: 1;
  text-align: center;
  max-width: 600px;
  padding: 0 24px;
}

.brand-title {
  font-size: 5rem;
  font-weight: 300;
  letter-spacing: -0.02em;
  margin-bottom: 16px;
}

.brand-subtitle {
  font-size: 1.25rem;
  color: var(--text-secondary);
  margin-bottom: 48px;
  font-weight: 300;
}

.primary-btn {
  background-color: var(--text-primary);
  color: var(--bg-color);
  padding: 16px 40px;
  border-radius: 100px;
  font-size: 1rem;
  font-weight: 500;
  letter-spacing: 0.05em;
  text-transform: uppercase;
}

.primary-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 10px 20px rgba(0,0,0,0.2);
}

/* Main Layout */
.main-layout {
  flex: 1;
  display: flex;
  flex-direction: column;
}

/* Navigation */
.top-nav {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  height: 80px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0 48px;
  z-index: 50;
  background: linear-gradient(to bottom, rgba(15,15,17,0.8) 0%, transparent 100%);
  backdrop-filter: blur(10px);
  -webkit-backdrop-filter: blur(10px);
}

.nav-brand {
  font-size: 1.5rem;
  font-weight: 500;
  letter-spacing: -0.02em;
}

.nav-actions {
  display: flex;
  align-items: center;
  gap: 24px;
}

.icon-btn {
  color: var(--text-primary);
  opacity: 0.7;
}

.icon-btn:hover {
  opacity: 1;
}

.user-avatar {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  background-color: var(--surface-color);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 0.875rem;
  font-weight: 500;
  border: 1px solid rgba(255,255,255,0.1);
}

/* Featured Section (Full bleed) */
.featured-section {
  position: relative;
  height: 80vh;
  min-height: 600px;
  display: flex;
  align-items: flex-end;
  padding: 80px 48px;
}

.featured-bg {
  position: absolute;
  inset: 0;
  background-size: cover;
  background-position: center;
  z-index: 0;
}

.featured-overlay {
  position: absolute;
  inset: 0;
  background: linear-gradient(to top, var(--bg-color) 0%, rgba(15,15,17,0.2) 60%, transparent 100%);
  z-index: 1;
}

.featured-content {
  position: relative;
  z-index: 2;
  max-width: 800px;
}

.category-tag {
  display: inline-block;
  font-size: 0.75rem;
  text-transform: uppercase;
  letter-spacing: 0.1em;
  color: var(--text-secondary);
  margin-bottom: 16px;
}

.featured-title {
  font-size: 4rem;
  font-weight: 300;
  line-height: 1.1;
  letter-spacing: -0.02em;
  margin-bottom: 12px;
}

.featured-author {
  font-size: 1.25rem;
  color: var(--text-secondary);
  margin-bottom: 40px;
}

.featured-actions {
  display: flex;
  gap: 16px;
}

.action-btn {
  padding: 14px 32px;
  border-radius: 100px;
  font-size: 0.875rem;
  font-weight: 500;
  display: flex;
  align-items: center;
  gap: 8px;
}

.view-btn {
  background-color: var(--text-primary);
  color: var(--bg-color);
}

.like-btn {
  background-color: rgba(255,255,255,0.1);
  color: var(--text-primary);
  backdrop-filter: blur(4px);
}

.like-btn:hover {
  background-color: rgba(255,255,255,0.2);
}

/* Shelf Section */
.shelf-section {
  padding: 40px 0 80px 48px;
}

.shelf-header {
  margin-bottom: 32px;
}

.shelf-header h3 {
  font-size: 1.5rem;
  font-weight: 400;
  margin-bottom: 8px;
}

.shelf-desc {
  font-size: 0.875rem;
  color: var(--text-secondary);
}

.shelf-scroll-container {
  overflow-x: auto;
  padding-bottom: 24px;
  scrollbar-width: none; /* Firefox */
}

.shelf-scroll-container::-webkit-scrollbar {
  display: none; /* Chrome/Safari */
}

.shelf-track {
  display: flex;
  gap: 24px;
  padding-right: 48px; /* End padding */
}

.book-item {
  width: 220px;
  flex-shrink: 0;
  cursor: pointer;
}

.book-cover {
  width: 100%;
  aspect-ratio: 2/3;
  background-color: var(--surface-color);
  background-size: cover;
  background-position: center;
  border-radius: 8px;
  margin-bottom: 16px;
  position: relative;
  overflow: hidden;
  transition: transform 0.4s cubic-bezier(0.16, 1, 0.3, 1);
  display: flex;
  align-items: center;
  justify-content: center;
}

.book-cover-text {
  font-size: 4rem;
  font-weight: 300;
  color: rgba(255,255,255,0.1);
}

.book-item:hover .book-cover {
  transform: translateY(-8px);
}

.book-cover-overlay {
  position: absolute;
  inset: 0;
  background-color: rgba(0,0,0,0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 16px;
  opacity: 0;
  transition: opacity 0.3s ease;
}

.book-cover-overlay.is-active {
  opacity: 1;
}

.quick-action {
  width: 48px;
  height: 48px;
  border-radius: 50%;
  background-color: rgba(255,255,255,0.2);
  color: white;
  display: flex;
  align-items: center;
  justify-content: center;
  backdrop-filter: blur(4px);
}

.quick-action:hover {
  background-color: white;
  color: black;
  transform: scale(1.05);
}

.book-title {
  font-size: 1rem;
  font-weight: 500;
  margin-bottom: 4px;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.book-author {
  font-size: 0.875rem;
  color: var(--text-secondary);
}

/* Utility states */
.success-state {
  color: #22c55e !important;
}

/* Responsive adjustments */
@media (max-width: 768px) {
  .top-nav {
    padding: 0 24px;
  }
  .featured-section {
    padding: 80px 24px 40px;
    height: 70vh;
  }
  .featured-title {
    font-size: 2.5rem;
  }
  .shelf-section {
    padding-left: 24px;
  }
}
</style>