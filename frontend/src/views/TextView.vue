<script setup>
import { reactive } from 'vue'

import AppIcon from '../components/AppIcon.vue'
import CommandPanel from '../components/CommandPanel.vue'
import SegmentedControl from '../components/SegmentedControl.vue'
import ToolLayout from '../components/ToolLayout.vue'
import { HEX, spaced, TEXT_COLORS, TEXT_COMMANDS } from '../options.js'

const newSegment = (values) => ({
  text: '',
  color: 'white',
  hexColor: '#ffffff',
  bold: false,
  italic: false,
  underlined: false,
  strikethrough: false,
  obfuscated: false,
  ...values,
})

const form = reactive({
  cmdType: 'tellraw',
  target: '@s',
  segments: [newSegment({ text: 'Hello ', color: 'gold' }), newSegment({ text: 'World!', bold: true })],
})

const COLOR_OPTIONS = [...spaced(Object.keys(TEXT_COLORS)), { value: HEX, label: 'Hex...' }]
const TOGGLES = [
  { key: 'bold', letter: 'B', label: 'Bold' },
  { key: 'italic', letter: 'I', label: 'Italic' },
  { key: 'underlined', letter: 'U', label: 'Underlined' },
  { key: 'strikethrough', letter: 'S', label: 'Strikethrough' },
  { key: 'obfuscated', letter: 'O', label: 'Obfuscated' },
]

const colorOf = (segment) => (segment.color === HEX ? segment.hexColor : TEXT_COLORS[segment.color])

const styleOf = (segment) => ({
  color: colorOf(segment),
  fontWeight: segment.bold ? 700 : 400,
  fontStyle: segment.italic ? 'italic' : 'normal',
  textDecoration: [segment.underlined && 'underline', segment.strikethrough && 'line-through']
    .filter(Boolean).join(' ') || 'none',
})

// Obfuscated text is unreadable in game, so show other characters in its place.
const NOISE = '#%&@$?§¥£ØÆßÞ'
const shownText = ({ text, obfuscated }) =>
  obfuscated ? text.replace(/\S/g, (char, i) => NOISE[(char.charCodeAt(0) + i * 7) % NOISE.length]) : text
</script>

<template>
  <ToolLayout title="Text Generator">
    <div class="field">
      <span class="field-label">Command</span>
      <SegmentedControl v-model="form.cmdType" :options="TEXT_COMMANDS" label="Command" />
    </div>
    <label class="field">
      <span class="field-label">Target</span>
      <input v-model="form.target" class="input mono" spellcheck="false" />
    </label>

    <section class="stack">
      <h2 class="section-label">Text Segments</h2>
      <div v-for="(segment, i) in form.segments" :key="i" class="card segment">
        <div class="line">
          <input v-model="segment.text" class="input" :aria-label="`Segment ${i + 1} text`" placeholder="Text" />
          <button type="button" class="icon-btn" :aria-label="`Remove segment ${i + 1}`" @click="form.segments.splice(i, 1)">
            <AppIcon name="close" :size="14" />
          </button>
        </div>
        <div class="line wrap">
          <span class="swatch" :style="{ background: colorOf(segment) }" />
          <select v-model="segment.color" class="input color" :aria-label="`Segment ${i + 1} color`">
            <option v-for="color in COLOR_OPTIONS" :key="color.value" :value="color.value">{{ color.label }}</option>
          </select>
          <input
            v-if="segment.color === HEX" v-model="segment.hexColor" type="color" class="input picker"
            :aria-label="`Segment ${i + 1} hex color`"
          />
          <div class="toggles">
            <button
              v-for="toggle in TOGGLES" :key="toggle.key" type="button" :class="[toggle.key, { on: segment[toggle.key] }]"
              :aria-pressed="segment[toggle.key]" :aria-label="toggle.label" :title="toggle.label"
              @click="segment[toggle.key] = !segment[toggle.key]"
            >{{ toggle.letter }}</button>
          </div>
        </div>
      </div>
      <button type="button" class="btn small add" @click="form.segments.push(newSegment())">+ Add Segment</button>
    </section>

    <template #side>
      <section class="card">
        <h2 class="section-label preview-title">Preview</h2>
        <div class="preview"><span v-for="(segment, i) in form.segments" :key="i" :style="styleOf(segment)">{{ shownText(segment) }}</span></div>
      </section>
      <CommandPanel endpoint="/api/tools/text" :data="form" />
    </template>
  </ToolLayout>
</template>

<style scoped>
.segment { display: flex; flex-direction: column; gap: 10px; padding: 12px; }
.line { display: flex; align-items: center; gap: 8px; }
.wrap { flex-wrap: wrap; }
.swatch { width: 16px; height: 16px; border: 1px solid var(--border-hover); border-radius: 4px; }
.color { width: 150px; }
.picker { width: 48px; }
.toggles { display: flex; gap: 4px; margin-left: auto; }
.toggles button { width: 30px; height: 30px; padding: 0; border: 1px solid var(--border); border-radius: 5px; background: var(--input); font-size: 13px; transition: color 0.12s, border-color 0.12s; }
.toggles button:hover { border-color: var(--border-hover); color: var(--text-h); }
.toggles .on, .toggles .on:hover { border-color: var(--accent-border); background: var(--accent-bg); color: var(--accent); }
.bold { font-weight: 700; }
.italic { font-style: italic; }
.underlined { text-decoration: underline; }
.strikethrough { text-decoration: line-through; }
.add { align-self: flex-start; }
.preview-title { padding: 12px 14px; border-bottom: 1px solid var(--border); }
.preview { min-height: 64px; padding: 16px 14px; border-radius: 0 0 8px 8px; background: #1c1c1c; font-size: 16px; overflow-wrap: anywhere; white-space: pre-wrap; }
</style>
