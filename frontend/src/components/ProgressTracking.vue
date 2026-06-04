<template>
  <div class="page">
    <h1>📊 进度追踪</h1>
    <p>记录训练和身体数据，查看你的进步</p>

    <div class="tabs">
      <span :class="['tab', {on: tab=='stats'}]" @click="tab='stats'">📈 统计总览</span>
      <span :class="['tab', {on: tab=='log'}]" @click="tab='log'">🏋️ 记录训练</span>
      <span :class="['tab', {on: tab=='measure'}]" @click="tab='measure'">📏 记录身体</span>
      <span :class="['tab', {on: tab=='history'}]" @click="tab='history'">📋 训练历史</span>
    </div>

    <!-- 统计总览 -->
    <div v-if="tab=='stats'" class="card">
      <div v-if="statsLoading">加载中...</div>
      <div v-else-if="statsError" class="empty">{{ statsError }}</div>
      <div v-else>
        <div class="stat-grid">
          <div class="stat-item"><span class="stat-num">{{ stats.total_workouts || 0 }}</span><span class="stat-lbl">总训练次数</span></div>
          <div class="stat-item"><span class="stat-num">{{ stats.total_minutes || 0 }}</span><span class="stat-lbl">总分钟数</span></div>
          <div class="stat-item"><span class="stat-num">{{ stats.recent_7_days || 0 }}</span><span class="stat-lbl">本周训练</span></div>
          <div class="stat-item"><span class="stat-num">{{ stats.current_streak || 0 }}</span><span class="stat-lbl">连续天数</span></div>
        </div>
        <button class="btn secondary" @click="refreshStats" style="margin-top:12px">🔄 刷新</button>
      </div>
    </div>

    <!-- 记录训练 -->
    <div v-if="tab=='log'" class="card">
      <div class="field"><label>训练标题</label><input v-model="logForm.title" placeholder="如：胸肌日 / 推拉腿-推力" /></div>
      <div class="field"><label>时长（分钟）</label><input v-model.number="logForm.duration" type="number" /></div>
      <div class="field"><label>努力程度 RPE (1-10)</label>
        <div class="rpe-row">
          <span v-for="n in 10" :key="n" :class="['rpe-btn', {on: logForm.rpe==n}]" @click="logForm.rpe=n">{{ n }}</span>
        </div>
      </div>
      <div class="field"><label>动作（JSON格式，可选）</label>
        <textarea v-model="logForm.exercises" rows="3" placeholder='[{"exercise_name":"杠铃卧推","muscle_group":"胸","sets":4,"reps":"8-12","weight_kg":60}]'></textarea>
      </div>
      <button class="btn" @click="submitWorkout" :disabled="logLoading">{{ logLoading ? '提交中...' : '✅ 记录训练' }}</button>
      <div v-if="logResult" class="result-box">{{ logResult }}</div>
    </div>

    <!-- 记录身体数据 -->
    <div v-if="tab=='measure'" class="card">
      <div class="row3">
        <div class="field"><label>体重 (kg)</label><input v-model.number="mForm.weight" type="number" step="0.1" /></div>
        <div class="field"><label>体脂率 (%)</label><input v-model.number="mForm.bf" type="number" step="0.1" /></div>
        <div class="field"><label>腰围 (cm)</label><input v-model.number="mForm.waist" type="number" step="0.1" /></div>
      </div>
      <div class="row3">
        <div class="field"><label>胸围 (cm)</label><input v-model.number="mForm.chest" type="number" step="0.1" /></div>
        <div class="field"><label>臂围 (cm)</label><input v-model.number="mForm.arm" type="number" step="0.1" /></div>
        <div class="field"><label>腿围 (cm)</label><input v-model.number="mForm.thigh" type="number" step="0.1" /></div>
      </div>
      <button class="btn" @click="submitMetrics" :disabled="mLoading">{{ mLoading ? '提交中...' : '✅ 记录身体数据' }}</button>
      <div v-if="mResult" class="result-box">{{ mResult }}</div>
    </div>

    <!-- 训练历史 -->
    <div v-if="tab=='history'" class="card">
      <div v-if="histLoading">加载中...</div>
      <div v-else-if="histError" class="empty">{{ histError }}</div>
      <div v-else-if="histData.length === 0" class="empty">暂无训练记录</div>
      <div v-else>
        <div v-for="w in histData" :key="w.id" class="hist-item">
          <div class="hist-date">{{ w.date }}</div>
          <div class="hist-main">
            <strong>{{ w.title }}</strong>
            <span class="hist-meta">{{ w.duration_minutes }}分钟 · RPE{{ w.perceived_effort }}</span>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import axios from 'axios'
const UID = 'default_user'

export default {
  data() {
    return {
      tab: 'stats',
      // stats
      stats: {}, statsLoading: true, statsError: '',
      // log workout
      logForm: { title: '', duration: 45, rpe: 7, exercises: '' },
      logLoading: false, logResult: '',
      // metrics
      mForm: { weight: 70, bf: null, waist: null, chest: null, arm: null, thigh: null },
      mLoading: false, mResult: '',
      // history
      histData: [], histLoading: false, histError: '',
    }
  },
  mounted() { this.refreshStats() },
  methods: {
    async refreshStats() {
      this.statsLoading = true; this.statsError = ''
      try { const r = await axios.get(`/api/workout/stats/${UID}`); this.stats = r.data }
      catch(e) { this.statsError = '请先启动后端服务' }
      this.statsLoading = false
    },
    async submitWorkout() {
      this.logLoading = true; this.logResult = ''
      try {
        let exercises = []
        if (this.logForm.exercises.trim()) {
          try { exercises = JSON.parse(this.logForm.exercises) }
          catch { this.logResult = '❌ JSON格式错误'; this.logLoading = false; return }
        }
        const r = await axios.post('/api/workout', {
          user_id: UID, title: this.logForm.title,
          duration_minutes: this.logForm.duration,
          perceived_effort: this.logForm.rpe, exercises
        })
        this.logResult = '✅ 训练记录成功！'
        this.refreshStats()
      } catch(e) { this.logResult = '❌ 记录失败' }
      this.logLoading = false
    },
    async submitMetrics() {
      this.mLoading = true; this.mResult = ''
      try {
        await axios.post('/api/metrics', {
          user_id: UID, weight_kg: this.mForm.weight,
          body_fat_pct: this.mForm.bf || null,
          waist_cm: this.mForm.waist || null,
          chest_cm: this.mForm.chest || null,
          arm_cm: this.mForm.arm || null,
          thigh_cm: this.mForm.thigh || null,
        })
        this.mResult = '✅ 身体数据记录成功！'
      } catch(e) { this.mResult = '❌ 记录失败' }
      this.mLoading = false
    },
    async loadHistory() {
      this.histLoading = true; this.histError = ''
      try { const r = await axios.get(`/api/workout/${UID}`); this.histData = r.data.workouts || [] }
      catch(e) { this.histError = '加载失败' }
      this.histLoading = false
    },
  },
  watch: {
    tab(n) { if (n == 'history') this.loadHistory() },
  },
}
</script>

<style scoped>
.page { padding: 24px; }
.page h1 { margin: 0 0 4px; }
.page>p { color: #888; font-size: 0.9rem; margin: 0 0 16px; }
.tabs { display: flex; gap: 6px; margin-bottom: 16px; flex-wrap: wrap; }
.tab { padding: 6px 14px; border-radius: 8px; background: #1a1a2e; border: 1px solid #333; cursor: pointer; font-size: 0.85rem; }
.tab.on { border-color: #22c55e; background: #22c55e22; color: #22c55e; }
.card { background: #111; border-radius: 12px; padding: 20px; border: 1px solid #222; margin-bottom: 16px; }
.stat-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }
.stat-item { background: #1a1a2e; border-radius: 10px; padding: 16px; text-align: center; }
.stat-num { display: block; font-size: 2rem; font-weight: 700; color: #22c55e; }
.stat-lbl { font-size: 0.8rem; color: #888; }
.field { margin-bottom: 12px; }
.field label { font-size: 0.85rem; color: #aaa; margin-bottom: 4px; display: block; }
.field input, .field textarea { width: 100%; padding: 8px 10px; border-radius: 6px; border: 1px solid #333; background: #0a0a0a; color: #eee; outline: none; box-sizing: border-box; font-family: inherit; }
.field textarea { resize: vertical; }
.row3 { display: flex; gap: 10px; }
.row3 .field { flex: 1; }
.rpe-row { display: flex; gap: 4px; }
.rpe-btn { width: 32px; height: 32px; border-radius: 6px; background: #1a1a2e; border: 1px solid #333; display: flex; align-items: center; justify-content: center; cursor: pointer; font-size: 0.85rem; }
.rpe-btn.on { background: #22c55e22; border-color: #22c55e; color: #22c55e; }
.btn { width: 100%; padding: 12px; border-radius: 8px; border: none; background: #22c55e; color: #000; font-weight: 600; cursor: pointer; font-size: 0.95rem; }
.btn:disabled { opacity: 0.4; }
.btn.secondary { background: #1a1a2e; color: #eee; border: 1px solid #333; }
.result-box { margin-top: 12px; padding: 12px; background: #1a1a2e; border-radius: 8px; font-size: 0.9rem; white-space: pre-wrap; }
.hist-item { display: flex; gap: 12px; padding: 10px 0; border-bottom: 1px solid #1a1a2e; }
.hist-item:last-child { border: none; }
.hist-date { color: #888; font-size: 0.85rem; min-width: 80px; }
.hist-main strong { color: #eee; display: block; }
.hist-meta { color: #888; font-size: 0.8rem; }
.empty { color: #666; padding: 20px; text-align: center; }
</style>
