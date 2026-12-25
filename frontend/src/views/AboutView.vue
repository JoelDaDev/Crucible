<script setup>
const FEATURES = [
  'Blocks, items, recipes, paintings, structures and equipment sets, each with its own editor.',
  'Searchable vanilla ID lists that also accept any ID you type.',
  'Textures, models and structure files stored inside a single .crucible.json project file.',
  'Export to a datapack zip and a resource pack zip.',
  'Tools for potion and styled text commands.',
  'Runs as a website or as a desktop app.',
]
const STACK = [
  { label: 'Frontend', value: 'Vue 3, Vite' },
  { label: 'Backend', value: 'Python, FastAPI' },
  { label: 'Desktop', value: 'pywebview' },
  { label: 'Game Data', value: 'Dripstone' },
]
</script>

<template>
  <div class="about">
    <h1>Crucible</h1>
    <p>A visual editor for Minecraft datapacks and resource packs.</p>

    <section class="card">
      <h2>What is Crucible?</h2>
      <p>
        Create custom blocks, items, recipes, paintings, structures and equipment sets without
        hand-writing JSON, then export the packs.
      </p>
    </section>
    <section class="card">
      <h2>Features</h2>
      <ul><li v-for="feature in FEATURES" :key="feature">{{ feature }}</li></ul>
    </section>
    <section class="card">
      <h2>Data</h2>
      <p>Vanilla IDs come from Dripstone, per pack version. Versions 26.1 to 26.4 are supported.</p>
    </section>
    <section class="card">
      <h2>Tech Stack</h2>
      <dl>
        <div v-for="part in STACK" :key="part.label"><dt>{{ part.label }}</dt><dd>{{ part.value }}</dd></div>
      </dl>
    </section>
  </div>
</template>

<style scoped>
.about { width: 100%; max-width: 728px; margin: 0 auto; padding: 40px 24px 56px; }
h1 { margin-bottom: 4px; font-size: 32px; letter-spacing: -0.03em; }
.card { margin-top: 16px; padding: 18px 20px; }
.about > p { margin-bottom: 24px; }
h2 { margin-bottom: 8px; font-size: 15px; }
ul { padding-left: 18px; }
li + li { margin-top: 4px; }
dl { display: grid; grid-template-columns: 1fr 1fr; gap: 14px; margin: 0; }
dt { font-size: 12px; }
dd { margin: 0; color: var(--text-h); }
@media (max-width: 480px) { .about { padding: 28px 16px 40px; } }
</style>
