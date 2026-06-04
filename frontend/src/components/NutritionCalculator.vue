<template>
  <div class="page">
    <h1>🥩 营养计算器</h1>
    <p>由🥩 营养师Agent计算个性化饮食方案</p>

    <div class="card">
      <div class="row3">
        <div class="field"><label>体重 (kg)</label><input v-model.number="f.w" type="number" step="0.1" /></div>
        <div class="field"><label>身高 (cm)</label><input v-model.number="f.h" type="number" /></div>
        <div class="field"><label>年龄</label><input v-model.number="f.a" type="number" /></div>
      </div>
      <div class="field"><label>性别</label>
        <div class="opts">
          <span :class="['opt',{on:f.g=='男'}]" @click="f.g='男'">男</span>
          <span :class="['opt',{on:f.g=='女'}]" @click="f.g='女'">女</span>
        </div>
      </div>
      <div class="field"><label>活动量</label>
        <div class="opts">
          <span v-for="a in acts" :key="a" :class="['opt',{on:f.ac==a}]" @click="f.ac=a">{{ a }}</span>
        </div>
      </div>
      <div class="field"><label>目标</label>
        <div class="opts">
          <span :class="['opt',{on:f.goal=='减脂'}]" @click="f.goal='减脂'">减脂</span>
          <span :class="['opt',{on:f.goal=='增肌'}]" @click="f.goal='增肌'">增肌</span>
          <span :class="['opt',{on:f.goal=='维持'}]" @click="f.goal='维持'">维持</span>
        </div>
      </div>
      <div class="field"><label>每日几餐</label>
        <div class="opts">
          <span v-for="n in [3,4,5,6]" :key="n" :class="['opt',{on:f.meals==n}]" @click="f.meals=n">{{ n }}餐</span>
        </div>
      </div>
      <button class="btn" @click="calc" :disabled="loading">{{ loading ? '🥩 营养师计算中...' : '🥩 计算营养方案' }}</button>
      <div v-if="agentUsed && result" class="agent-badge">🤖 由 <strong>{{ agentUsed }}</strong> 计算</div>
    </div>
    <div v-if="result" class="card"><pre>{{ result }}</pre></div>
  </div>
</template>

<script>
import axios from 'axios'
export default {
  data() {
    return {
      acts: ['久坐不动','轻度运动','中度运动','大量运动','专业运动员'],
      f: { w: 70, h: 175, a: 25, g: '男', ac: '中度运动', goal: '减脂', meals: 3 },
      result: '', loading: false, agentUsed: '',
    }
  },
  methods: {
    async calc() {
      this.loading = true; this.result = ''; this.agentUsed = ''
      try {
        const r = await axios.post('/api/chat', {
          message: `计算营养方案：体重${this.f.w}kg 身高${this.f.h}cm 年龄${this.f.a} 性别${this.f.g} 活动量${this.f.ac} 目标${this.f.goal} ${this.f.meals}餐`,
          user_id: 'default_user'
        })
        this.result = r.data.reply
        this.agentUsed = r.data.agent_used || '营养师'
      } catch { this.result = '❌ 连接失败' }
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
.row3 { display: flex; gap: 12px; }
.row3 .field { flex: 1; }
.field { margin-bottom: 14px; }
.field label { font-size: 0.85rem; color: #aaa; margin-bottom: 6px; display: block; }
.field input { width: 100%; padding: 8px 10px; border-radius: 6px; border: 1px solid #333; background: #0a0a0a; color: #eee; outline: none; box-sizing: border-box; }
.opts { display: flex; gap: 6px; flex-wrap: wrap; }
.opt { padding: 6px 14px; border-radius: 6px; background: #1a1a2e; border: 1px solid #333; cursor: pointer; font-size: 0.9rem; }
.opt.on { border-color: #22c55e; background: #22c55e22; color: #22c55e; }
.btn { width: 100%; padding: 12px; border-radius: 8px; border: none; background: #22c55e; color: #000; font-weight: 600; cursor: pointer; font-size: 1rem; }
.btn:disabled { opacity: 0.4; }
.agent-badge { margin-top: 8px; text-align: center; font-size: 0.8rem; color: #888; }
.agent-badge strong { color: #22c55e; }
.card pre { margin: 0; white-space: pre-wrap; font-family: inherit; font-size: 0.9rem; line-height: 1.6; }
</style>
