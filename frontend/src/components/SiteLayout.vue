<template>
  <div class="site">
    <header>
      <RouterLink to="/" class="wordmark">Crucible</RouterLink>
      <nav>
        <RouterLink to="/">Home</RouterLink>
        <RouterLink to="/tools" :class="{ current: $route.path.startsWith('/tools') }">Tools</RouterLink>
        <RouterLink to="/about">About</RouterLink>
      </nav>
    </header>
    <main><slot /></main>
    <footer>© 2026 JoelDaDev · Crucible</footer>
  </div>
</template>

<style scoped>
.site { display: flex; flex-direction: column; min-height: 100dvh; }
header {
  position: sticky;
  top: 0;
  z-index: 10;
  display: flex;
  align-items: center;
  justify-content: space-between;
  height: 52px;
  padding: 0 24px;
  border-bottom: 1px solid var(--border);
  background: var(--surface);
}
.wordmark { color: var(--text-h); font-size: 15px; font-weight: 700; letter-spacing: -0.02em; }
nav { display: flex; gap: 20px; font-size: 13px; }
nav a { padding: 4px 0; transition: color 0.12s; }
nav a:hover { color: var(--text-h); }
nav a.router-link-exact-active, nav a.current { color: var(--accent); }
main { display: flex; flex: 1; flex-direction: column; }
footer { padding: 16px 24px; border-top: 1px solid var(--border); font-size: 12px; text-align: center; }
@media (max-width: 480px) {
  header { padding: 0 16px; }
  nav { gap: 16px; }
}
</style>
