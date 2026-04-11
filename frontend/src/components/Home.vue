<template>
  <div class="app-container">
    <!-- Login Overlay -->
    <transition name="fade">
      <div v-if="!userId" class="hero-overlay">
        <div class="hero-content">
          <h1 class="brand-title">Lumina</h1>
          <p class="brand-subtitle">Curated reading for the curious mind.</p>
          <div class="login-box">
            <h3>Welcome Back</h3>
            <p>Please login to view your personalized recommendations.</p>
            <button class="primary-btn" @click="mockLogin">
              Login to Library
            </button>
          </div>
        </div>
      </div>
    </transition>

    <!-- Main Application -->
    <div v-if="userId" class="main-layout">
      <!-- Navigation -->
      <nav class="top-nav">
        <div class="nav-brand" @click="logout" style="cursor:pointer;" title="Click to logout">Lumina</div>
        <div class="nav-actions">
          <button class="demo-btn" @click="showExplanation = true">
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"></circle><path d="M9.09 9a3 3 0 0 1 5.83 1c0 2-3 3-3 3"></path><line x1="12" y1="17" x2="12.01" y2="17"></line></svg>
            Demo: Why these books?
          </button>
          <button class="demo-btn" @click="logout" title="Logout">
            Logout
          </button>
          <button class="icon-btn" @click="fetchRecommendations" title="Refresh Recommendations">
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21.5 2v6h-6M21.34 15.57a10 10 0 1 1-.59-10.42l5.67 5.67"/></svg>
          </button>
          <!-- Safely handle userId representation -->
          <div class="user-avatar" title="User ID">{{ getInitials(userId) }}</div>
        </div>
      </nav>

      <!-- Demo Explanation Modal -->
      <transition name="fade">
        <div v-if="showExplanation" class="modal-overlay" @click.self="showExplanation = false">
          <div class="modal-content">
            <div class="modal-header">
              <h2>Recommendation Analysis</h2>
              <button class="close-btn" @click="showExplanation = false">×</button>
            </div>
            <div class="modal-body">
              <div v-if="recoSource === 'collaborative_filtering'" class="analysis-section">
                <h3><span class="dot algorithm"></span> Collaborative Filtering (Item-CF)</h3>
                <p>The system found users with similar reading patterns. Your recommendations are highly influenced by books similar to what you've interacted with.</p>
              </div>
              <div v-else class="analysis-section">
                <h3><span class="dot popular"></span> Popularity Baseline (Cold Start)</h3>
                <p>Since you are a new user with no behavior history, we are showing you globally highly-rated and popular books to get you started.</p>
              </div>
              
              <div v-if="topCategories && topCategories.length > 0" class="analysis-section">
                <h3><span class="dot content"></span> Content-Based Dominance</h3>
                <p>We noticed a strong presence of <strong>{{ topCategories.join(' & ') }}</strong> in your list. The engine uses these categories to surface new books that don't have enough collaborative data yet.</p>
              </div>
            </div>
          </div>
        </div>
      </transition>

      <!-- Loading State -->
      <div v-if="isLoading" class="loading-state">
        <p>Loading your library...</p>
      </div>

      <!-- Content State -->
      <div v-else-if="!isLoading && books && books.length > 0" class="content-wrapper">
        <!-- Hero Section for the first recommended book -->
        <section v-if="featuredBook" class="featured-section">
          <div class="featured-bg" :style="{ backgroundImage: `url('https://images.unsplash.com/photo-1544716278-ca5e3f4abd8c?auto=format&fit=crop&q=80&w=2000&ixlib=rb-4.0.3')` }"></div>
          <div class="featured-overlay"></div>
          <div class="featured-content">
            <div class="featured-meta">
              <span class="category-tag">{{ featuredBook.categories || 'Uncategorized' }}</span>
              <h2 class="featured-title">{{ featuredBook.title || 'Unknown Title' }}</h2>
              <p class="featured-author">By {{ featuredBook.author || 'Unknown Author' }}</p>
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
        <section class="shelf-section" v-if="remainingBooks && remainingBooks.length > 0">
          <div class="shelf-header">
            <h3>For You</h3>
            <p class="shelf-desc">Based on your recent interactions</p>
          </div>
          
          <div class="shelf-scroll-container">
            <div class="shelf-track">
              <div 
                v-for="(book, index) in remainingBooks" 
                :key="book.id || index" 
                class="book-item"
                @mouseenter="hoveredBook = book.id"
                @mouseleave="hoveredBook = null"
              >
                <div class="book-cover" :style="{ backgroundColor: getCoverColor(index) }">
                  <div class="book-cover-text">{{ book.title ? book.title.substring(0, 1) : '?' }}</div>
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
                  <h4 class="book-title">{{ book.title || 'Unknown Title' }}</h4>
                  <p class="book-author">{{ book.author || 'Unknown Author' }}</p>
                </div>
              </div>
            </div>
          </div>
        </section>
      </div>

      <!-- Empty State -->
      <div v-else-if="!isLoading && (!books || books.length === 0)" class="empty-state">
        <p>No books available. Please try refreshing.</p>
        <button class="primary-btn" @click="fetchRecommendations" style="margin-top: 20px;">Refresh</button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { api } from '../api'

const userId = ref(localStorage.getItem('user_id') || '')
const books = ref([])
const recoSource = ref('')
const topCategories = ref([])
const hoveredBook = ref(null)
const showExplanation = ref(false)
const isLoading = ref(false)

const featuredBook = computed(() => {
  return books.value && books.value.length > 0 ? books.value[0] : null
})

const remainingBooks = computed(() => {
  return books.value && books.value.length > 1 ? books.value.slice(1) : []
})

const getInitials = (id) => {
  if (!id) return '??';
  return String(id).substring(0, 2).toUpperCase();
}

const getCoverColor = (index) => {
  const colors = ['#1e293b', '#334155', '#475569', '#0f172a', '#1e1b4b', '#312e81'];
  return colors[index % colors.length];
}

const mockLogin = async () => {
  // Try to use a known user id to show collaborative filtering if possible
  const id = (typeof crypto !== 'undefined' && crypto.randomUUID) 
    ? crypto.randomUUID() 
    : Math.random().toString(36).substring(2, 15) + Date.now().toString(36);
  localStorage.setItem('user_id', id)
  userId.value = id
  await fetchRecommendations()
}

const logout = () => {
  localStorage.removeItem('user_id')
  userId.value = ''
  books.value = []
  recoSource.value = ''
  topCategories.value = []
}

const fetchRecommendations = async () => {
  if (!userId.value) return;
  
  isLoading.value = true;
  try {
    const res = await api.get(`/recommendations?user_id=${userId.value}`)
    console.log('Recommendations response:', res.data)
    
    if (res.data) {
      if (Array.isArray(res.data.books)) {
        books.value = res.data.books;
        recoSource.value = res.data.source || 'popularity';
        topCategories.value = res.data.top_categories || [];
      } else if (Array.isArray(res.data)) {
        // Fallback for older API format
        books.value = res.data;
      } else {
        books.value = [];
      }
    } else {
      books.value = [];
    }
  } catch (e) {
    console.error('Failed to fetch recommendations:', e)
    books.value = [];
  } finally {
    isLoading.value = false;
  }
}

const recordAction = async (bookId, actionType, weight) => {
  if (!bookId || !userId.value) return;
  
  try {
    await api.post(`/behaviors?user_id=${userId.value}`, {
      book_id: bookId,
      action_type: actionType,
      action_weight: weight
    })
    
    // Visual feedback
    const activeBtn = document.activeElement;
    if(activeBtn && activeBtn.tagName === 'BUTTON') {
      const originalHtml = activeBtn.innerHTML;
      activeBtn.innerHTML = '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="20 6 9 17 4 12"></polyline></svg>';
      activeBtn.classList.add('success-state');
      
      setTimeout(() => {
        if (activeBtn) {
          activeBtn.innerHTML = originalHtml;
          activeBtn.classList.remove('success-state');
        }
      }, 1000);
    }
  } catch (e) {
    console.error('Failed to record action:', e)
  }
}

onMounted(() => {
  if (userId.value) {
    fetchRecommendations()
  }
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

.content-wrapper {
  flex: 1;
  display: flex;
  flex-direction: column;
}

.loading-state, .empty-state {
  flex: 1;
  min-height: 100vh;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  font-size: 1.2rem;
  color: var(--text-secondary);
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
  margin-bottom: 32px;
  font-weight: 300;
}

.login-box {
  background: rgba(0, 0, 0, 0.4);
  backdrop-filter: blur(12px);
  border: 1px solid rgba(255, 255, 255, 0.1);
  padding: 32px;
  border-radius: 16px;
  max-width: 400px;
  margin: 0 auto;
}

.login-box h3 {
  font-size: 1.5rem;
  margin-bottom: 12px;
}

.login-box p {
  color: var(--text-secondary);
  margin-bottom: 24px;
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

.demo-btn {
  display: flex;
  align-items: center;
  gap: 8px;
  color: var(--text-secondary);
  font-size: 0.875rem;
  padding: 8px 16px;
  border-radius: 100px;
  border: 1px solid rgba(255,255,255,0.1);
  background: rgba(0,0,0,0.2);
  backdrop-filter: blur(4px);
}

.demo-btn:hover {
  color: var(--text-primary);
  border-color: rgba(255,255,255,0.3);
  background: rgba(255,255,255,0.05);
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

/* Modal */
.modal-overlay {
  position: fixed;
  inset: 0;
  background: rgba(0,0,0,0.7);
  backdrop-filter: blur(8px);
  z-index: 200;
  display: flex;
  align-items: center;
  justify-content: center;
}

.modal-content {
  background: var(--surface-color);
  border: 1px solid rgba(255,255,255,0.1);
  border-radius: 16px;
  width: 90%;
  max-width: 500px;
  box-shadow: 0 24px 48px rgba(0,0,0,0.4);
  overflow: hidden;
}

.modal-header {
  padding: 24px;
  border-bottom: 1px solid rgba(255,255,255,0.05);
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.modal-header h2 {
  font-size: 1.25rem;
  font-weight: 500;
}

.close-btn {
  font-size: 1.5rem;
  color: var(--text-secondary);
  line-height: 1;
}

.close-btn:hover {
  color: var(--text-primary);
}

.modal-body {
  padding: 24px;
}

.analysis-section {
  margin-bottom: 24px;
}

.analysis-section:last-child {
  margin-bottom: 0;
}

.analysis-section h3 {
  font-size: 1rem;
  font-weight: 500;
  margin-bottom: 8px;
  display: flex;
  align-items: center;
  gap: 8px;
}

.dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
}

.dot.algorithm { background-color: #3b82f6; }
.dot.content { background-color: #10b981; }
.dot.popular { background-color: #8b5cf6; }

.analysis-section p {
  font-size: 0.875rem;
  color: var(--text-secondary);
  line-height: 1.6;
  padding-left: 16px;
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