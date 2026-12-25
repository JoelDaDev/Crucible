<script setup>
import { reactive } from 'vue'

import AppIcon from '../components/AppIcon.vue'
import CommandPanel from '../components/CommandPanel.vue'
import GameDataNotice from '../components/GameDataNotice.vue'
import NumberField from '../components/NumberField.vue'
import SearchSelect from '../components/SearchSelect.vue'
import SegmentedControl from '../components/SegmentedControl.vue'
import ToolLayout from '../components/ToolLayout.vue'
import { gamedata, loadGameData } from '../gamedata.js'
import { AMPLIFIERS, NEWEST_VERSION, POTION_TYPES } from '../options.js'

const newEffect = (duration) =>
  ({ id: 'minecraft:speed', duration, amplifier: 0, showParticles: true, ambient: false })

const form = reactive({
  potionType: 'minecraft:potion',
  target: '@s',
  count: 1,
  useColor: false,
  colorHex: '#c060ff',
  customName: '',
  effects: [newEffect(60)],
})

loadGameData(NEWEST_VERSION)
</script>

<template>
  <ToolLayout title="Potion Generator">
    <GameDataNotice />
    <div class="field">
      <span class="field-label">Potion Type</span>
      <SegmentedControl v-model="form.potionType" :options="POTION_TYPES" label="Potion Type" />
    </div>
    <div class="row">
      <label class="field">
        <span class="field-label">Target</span>
        <input v-model="form.target" class="input mono" spellcheck="false" />
      </label>
      <label class="field">
        <span class="field-label">Count</span>
        <NumberField v-model="form.count" :fallback="1" :min="1" :max="99" />
      </label>
    </div>
    <label class="field">
      <span class="field-label">Custom Name</span>
      <input v-model="form.customName" class="input" placeholder="Leave blank to omit" />
    </label>
    <div class="color">
      <label class="check"><input v-model="form.useColor" type="checkbox" /> Custom Color</label>
      <template v-if="form.useColor">
        <input v-model="form.colorHex" type="color" class="input" aria-label="Potion color" />
        <span class="mono">{{ form.colorHex }}</span>
      </template>
    </div>

    <section class="stack">
      <h2 class="section-label">Effects</h2>
      <div v-for="(effect, i) in form.effects" :key="i" class="card effect">
        <div class="main">
          <label class="field">
            <span class="field-label">Effect</span>
            <SearchSelect v-model="effect.id" :options="gamedata.lists.effects" />
          </label>
          <label class="field">
            <span class="field-label">Duration (s)</span>
            <NumberField v-model="effect.duration" :fallback="30" :min="1" :max="3599" />
          </label>
          <label class="field">
            <span class="field-label">Amplifier</span>
            <select v-model="effect.amplifier" class="input">
              <option v-for="level in AMPLIFIERS" :key="level.value" :value="level.value">{{ level.label }}</option>
            </select>
          </label>
          <button type="button" class="icon-btn" :aria-label="`Remove effect ${i + 1}`" @click="form.effects.splice(i, 1)">
            <AppIcon name="close" :size="14" />
          </button>
        </div>
        <div class="flags">
          <label class="check"><input v-model="effect.showParticles" type="checkbox" /> Show Particles</label>
          <label class="check"><input v-model="effect.ambient" type="checkbox" /> Ambient</label>
        </div>
      </div>
      <button type="button" class="btn small add" @click="form.effects.push(newEffect(30))">+ Add Effect</button>
    </section>

    <template #side><CommandPanel endpoint="/api/tools/potion" :data="form" /></template>
  </ToolLayout>
</template>

<style scoped>
.color { display: flex; align-items: center; gap: 12px; min-height: 35px; color: var(--text-h); font-size: 13px; }
.color .input { width: 48px; }
.effect { display: flex; flex-direction: column; gap: 12px; padding: 14px; }
.main { display: grid; grid-template-columns: minmax(0, 1fr) 96px 84px 26px; gap: 10px; align-items: end; }
.main .icon-btn { margin-bottom: 5px; }
.flags { display: flex; flex-wrap: wrap; gap: 8px 20px; }
.add { align-self: flex-start; }
@media (max-width: 560px) {
  .main { grid-template-columns: 1fr 1fr 26px; }
  .main .field:first-child { grid-column: 1 / -1; }
}
</style>
