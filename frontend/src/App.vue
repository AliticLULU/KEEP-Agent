<template>
  <div class="app">
    <nav class="sidebar">
      <div class="logo">GA</div>
      <router-link v-for="item in nav" :key="item.path" :to="item.path" class="nav-item">
        <span class="nav-icon">{{ item.icon }}</span>
        <span class="nav-label">{{ item.label }}</span>
      </router-link>
      <div class="sidebar-spacer"></div>
      <div class="version">v2.0</div>
    </nav>
    <main class="main"><router-view /></main>
  </div>
</template>

<script>
export default {
  data() {
    return {
      nav: [
        { path: '/', icon: '💬', label: 'AI 对话' },
        { path: '/workout', icon: '🎯', label: '训练计划' },
        { path: '/nutrition', icon: '🥩', label: '营养计算' },
        { path: '/progress', icon: '📊', label: '进度追踪' },
        { path: '/health', icon: '💚', label: '健康顾问' },
      ],
    }
  },
}
</script>

<style>
* { margin: 0; padding: 0; box-sizing: border-box; }
body { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Noto Sans SC", sans-serif; background: #0a0a0a; color: #eee; }
.app { display: flex; height: 100vh; }
.sidebar { width: 64px; background: #111; border-right: 1px solid #222; display: flex; flex-direction: column; align-items: center; padding: 16px 0; gap: 4px; flex-shrink: 0; }
.logo { font-size: 1.1rem; font-weight: 800; color: #22c55e; margin-bottom: 16px; letter-spacing: 1px; }
.nav-item { display: flex; flex-direction: column; align-items: center; gap: 2px; padding: 8px 6px; border-radius: 8px; text-decoration: none; color: #888; width: 48px; transition: all 0.2s; }
.nav-item:hover { background: #1a1a2e; color: #eee; }
.nav-item.router-link-active { background: #22c55e22; color: #22c55e; }
.nav-icon { font-size: 1.3rem; }
.nav-label { font-size: 0.55rem; text-align: center; line-height: 1.2; }
.sidebar-spacer { flex: 1; }
.version { font-size: 0.55rem; color: #444; padding: 8px 0; }
.main { flex: 1; overflow-y: auto; height: 100vh; }
</style>
