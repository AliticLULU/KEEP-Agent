<template>
  <div class="page">
    <h1>🎯 训练计划</h1>
    <p>由🏋️ 训练教练Agent生成个性化方案</p>

    <div class="card">
      <div class="field">
        <label>目标</label>
        <div class="opts">
          <span v-for="g in goals" :key="g.v" :class="['opt', {on: form.goal==g.v}]" @click="form.goal=g.v">{{ g.l }}</span>
        </div>
      </div>
      <div class="field">
        <label>场地</label>
        <div class="opts">
          <span v-for="e in envs" :key="e.v" :class="['opt', {on: form.env==e.v}]" @click="form.env=e.v">{{ e.l }}</span>
        </div>
      </div>
      <div class="field">
        <label>经验水平</label>
        <div class="opts">
          <span :class="['opt', {on: form.exp=='初学者'}]" @click="form.exp='初学者'">初学者</span>
          <span :class="['opt', {on: form.exp=='中级'}]" @click="form.exp='中级'">中级</span>
          <span :class="['opt', {on: form.exp=='高级'}]" @click="form.exp='高级'">高级</span>
        </div>
      </div>
      <div class="field">
        <label>每周训练天数 (3-6)</label>
        <input v-model.number="form.days" type="range" min="3" max="6" />
        <span class="range-val">{{ form.days }}天/周</span>
      </div>
      <button class="btn" @click="gen" :disabled="loading">{{ loading ? '🏋️ 训练教练生成中...' : '🎯 生成训练计划' }}</button>
      <div v-if="agentUsed && result" class="agent-badge">🤖 由 <strong>{{ agentUsed }}</strong> 生成</div>
    </div>
    <div v-if="result" class="card"><pre>{{ result }}</pre></div>
  </div>
</template>

<script>
import axios from 'axios'
export default {
  data() {
    return {
      goals: [{v:'增肌',l:'增肌'},{v:'减脂',l:'减脂'},{v:'居家',l:'居家'},{v:'增力',l:'增力'}],
      envs: [{v:'健身房',l:'健身房'},{v:'居家',l:'居家'},{v:'混合',l:'混合'}],
      form: { goal: '增肌', env: '健身房', exp: '中级', days: 4 },
      result: '', loading: false, agentUsed: '',
    }
  },
  methods: {
    async gen() {
      this.loading = true; this.result = ''; this.agentUsed = ''
      try {
        const r = await axios.post('/api/chat', {
          message: `帮我生成一个${this.form.goal}训练计划，场地：${this.form.env}，经验：${this.form.exp}，每周${this.form.days}天，请用generate_workout_plan工具生成详细计划`,
          user_id: 'default_user'
        })
        this.result = r.data.reply
        this.agentUsed = r.data.agent_used || '训练教练'
      } catch { this.result = '❌ 连接失败，请启动后端服务' }
      this.loading = false
    },
  },
}
</script>

<style scoped>
.page { padding: 24px; }
.page h1 { margin: 0 0 4px; color: #22c55e; }
.page>p { color: #888; font-size: 0.9rem; margin: 0 0 20px; }
.card { background: #111; border-radius: 12px; padding: 20px; margin-bottom: 16px; border: 1px solid #222; }
.field { margin-bottom: 14px; }
.field label { font-size: 0.85rem; color: #aaa; margin-bottom: 6px; display: block; }
.field input[type=range] { width: 100%; accent-color: #22c55e; }
.range-val { font-size: 0.85rem; color: #22c55e; font-weight: 500; }
.opts { display: flex; gap: 8px; flex-wrap: wrap; }
.opt { padding: 6px 14px; border-radius: 6px; background: #1a1a2e; border: 1px solid #333; cursor: pointer; font-size: 0.9rem; }
.opt.on { border-color: #22c55e; background: #22c55e22; color: #22c55e; }
.btn { width: 100%; padding: 12px; border-radius: 8px; border: none; background: #22c55e; color: #000; font-weight: 600; cursor: pointer; font-size: 1rem; }
.btn:disabled { opacity: 0.4; }
.agent-badge { margin-top: 8px; text-align: center; font-size: 0.8rem; color: #888; }
.agent-badge strong { color: #22c55e; }
.card pre { margin: 0; white-space: pre-wrap; font-family: inherit; font-size: 0.9rem; line-height: 1.6; }
</style>
