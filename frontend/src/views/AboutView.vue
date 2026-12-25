<script setup>
import { onMounted, ref } from 'vue'

import { get } from '../api.js'
import editor from '../assets/editor.webp'
import { NEWEST_VERSION, VERSIONS } from '../options.js'
import { isDesktop } from '../platform.js'

const CODE = 'https://github.com/JoelDaDev/Crucible'

const STEPS = [
  { title: 'Create', text: 'Add an entry, give it a name and drop in your textures. The dropdowns know the vanilla IDs, and your own entries show up in them too.' },
  { title: 'Export', text: 'Crucible checks the project for mistakes that could break a world, then gives you a datapack and a resource pack.' },
  { title: 'Play', text: 'Put both packs in place and run a give function to get everything you made. Players don’t need any mods.' },
]

const CREDITS = [
  { name: 'JoelDaDev', url: 'https://github.com/JoelDaDev', text: 'makes Crucible, Dripstone and mDirt' },
  { name: 'JustJoshinDev', url: 'https://github.com/JustJoshinDev', text: 'co-created mDirt, the project before Crucible' },
  { name: 'Admin', url: 'https://youtube.com/@WASDBuildTeam', text: 'came up with the custom block method mDirt used' },
  { name: 'Dripstone', url: 'https://github.com/JoelDaDev/Dripstone', text: 'supplies the vanilla IDs for every version' },
]

const version = ref('')
onMounted(async () => {
  try {
    version.value = (await get('/api/version')).version
  } catch {
    // The page works without it.
  }
})
</script>

<template>
  <div class="about">
    <section class="intro">
      <h1>Make Minecraft packs without writing JSON</h1>
      <p class="lead">
        Crucible is a free visual editor for blocks, items, recipes, paintings, structures and armor.
        Fill in a few fields, add your textures and export packs that run in vanilla Minecraft.
      </p>
      <div class="actions">
        <RouterLink to="/" class="btn solid">Open the editor</RouterLink>
        <a v-if="!isDesktop" :href="`${CODE}/releases/latest`" target="_blank" rel="noopener" class="btn outline">Download the app</a>
        <a :href="CODE" target="_blank" rel="noopener" class="btn">View the code</a>
      </div>
    </section>

    <img
      class="shot" :src="editor" width="2400" height="1400"
      alt="The Crucible editor: a list of custom ruby blocks, with one of them open and a texture on each side"
    />

    <section>
      <h2>How it works</h2>
      <ol class="steps">
        <li v-for="step in STEPS" :key="step.title"><h3>{{ step.title }}</h3><p>{{ step.text }}</p></li>
      </ol>
    </section>

    <section class="columns">
      <div>
        <h2>Why I made it</h2>
        <p>
          Making datapacks is tedious. One custom block takes a pile of files, and a single wrong ID can
          stop a world from loading.
        </p>
        <p>
          I first tried to fix that with mDirt, short for “making Datapacks is really tedious”. Crucible is
          the fresh start: it runs in the browser or as an app, and it finds mistakes before Minecraft does.
        </p>
        <p class="signed">JoelDaDev</p>
      </div>
      <div>
        <h2>Credits</h2>
        <ul>
          <li v-for="credit in CREDITS" :key="credit.name">
            <a :href="credit.url" target="_blank" rel="noopener">{{ credit.name }}</a> {{ credit.text }}
          </li>
        </ul>
      </div>
    </section>

    <section>
      <h2>The facts</h2>
      <dl>
        <div v-if="version"><dt>Version</dt><dd>{{ version }}</dd></div>
        <div><dt>Minecraft</dt><dd>Java Edition {{ VERSIONS[0] }} to {{ NEWEST_VERSION }}</dd></div>
        <div><dt>Runs on</dt><dd>Linux, Windows and the web</dd></div>
        <div><dt>Price</dt><dd>Free</dd></div>
        <div>
          <dt>License</dt>
          <dd><a :href="`${CODE}/blob/main/LICENSE`" target="_blank" rel="noopener">AGPLv3</a>, open source</dd>
        </div>
        <div><dt>Your packs</dt><dd>Yours to use, share and sell</dd></div>
        <div><dt>Also included</dt><dd><RouterLink to="/tools">Potion and text commands</RouterLink></dd></div>
        <div><dt>Built with</dt><dd>Vue, FastAPI and pywebview</dd></div>
        <div>
          <dt>Found a problem?</dt>
          <dd><a :href="`${CODE}/issues`" target="_blank" rel="noopener">Report it on GitHub</a></dd>
        </div>
      </dl>
      <p class="legal">
        Not an official Minecraft product. Not approved by or associated with Mojang or Microsoft.
      </p>
    </section>
  </div>
</template>

<style scoped>
.about { width: 100%; max-width: 1048px; margin: 0 auto; padding: 72px 24px 64px; font-size: 15px; line-height: 1.6; }
section + section, .shot + section { margin-top: 72px; }

.intro { max-width: 720px; }
h1 { font-size: clamp(34px, 6vw, 52px); letter-spacing: -0.035em; line-height: 1.06; text-wrap: balance; }
.lead { max-width: 60ch; margin-top: 18px; font-size: 17px; }
.actions { display: flex; flex-wrap: wrap; gap: 10px; margin-top: 28px; }
.actions .btn { padding: 10px 20px; font-size: 14px; }

.shot { display: block; width: 100%; height: auto; margin-top: 48px; border: 1px solid var(--border); border-radius: 8px; }

h2 { margin-bottom: 18px; font-size: 22px; letter-spacing: -0.02em; }
h3 { margin-bottom: 6px; font-size: 16px; }
.steps { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 32px; margin: 0; padding: 0; list-style-position: inside; }
.steps li::marker { color: var(--accent); font-weight: 600; }
.steps h3 { display: inline; }
.steps p { margin-top: 6px; }

.columns { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 48px; }
.columns p + p { margin-top: 12px; }
.signed { color: var(--text-h); }
ul { padding: 0; list-style: none; }
ul li + li { margin-top: 10px; }

dl { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 0 32px; margin: 0; }
dl div { padding: 14px 0; border-top: 1px solid var(--border); }
dt { font-size: 13px; }
dd { margin: 0; color: var(--text-h); }
ul a, dd a { color: var(--text-h); text-decoration: underline; text-decoration-color: var(--accent); text-underline-offset: 3px; }
ul a:hover, dd a:hover { color: var(--accent); }
.legal { margin-top: 24px; font-size: 13px; }

@media (max-width: 760px) {
  .about { padding: 44px 16px 48px; }
  section + section, .shot + section { margin-top: 52px; }
  .steps, .columns { grid-template-columns: minmax(0, 1fr); gap: 28px; }
  .columns { gap: 52px; }
  dl { grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 0 20px; }
}
</style>
