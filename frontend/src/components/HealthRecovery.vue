<template>
  <div class="page">
    <h1>💚 健康顾问</h1>
    <p>恢复评估、热身拉伸、伤病预防</p>

    <div class="tabs">
      <span :class="['tab', {on: tab=='recovery'}]" @click="tab='recovery'">🔄 恢复评估</span>
      <span :class="['tab', {on: tab=='warmup'}]" @click="tab='warmup'">🏃 热身方案</span>
      <span :class="['tab', {on: tab=='injury'}]" @click="tab='injury'">⚠️ 伤病预防</span>
      <span :class="['tab', {on: tab=='sleep'}]" @click="tab='sleep'">💤 睡眠建议</span>
    </div>

    <!-- 恢复评估 -->
    <div v-if="tab=='recovery'" class="card">
      <div class="row2">
        <div class="field"><label>睡眠 (小时)</label><input v-model.number="rForm.sleep" type="number" step="0.5" /></div>
        <div class="field"><label>酸痛 (1-10)</label><input v-model.number="rForm.sore" type="number" min="1" max="10" /></div>
      </div>
      <div class="row2">
        <div class="field"><label>压力 (1-10)</label><input v-model.number="rForm.stress" type="number" min="1" max="10" /></div>
        <div class="field"><label>上次强度</label>
          <div class="opts">
            <span :class="['opt',{on:rForm.intensity=='低'}]" @click="rForm.intensity='低'">低</span>
            <span :class="['opt',{on:rForm.intensity=='中等'}]" @click="rForm.intensity='中等'">中</span>
            <span :class="['opt',{on:rForm.intensity=='高'}]" @click="rForm.intensity='高'">高</span>
          </div>
        </div>
      </div>
      <button class="btn" @click="assessRecovery" :disabled="rLoading">{{ rLoading ? '评估中...' : '🔍 评估恢复状态' }}</button>
      <div v-if="rResult" class="result-box">{{ rResult }}</div>
    </div>

    <!-- 热身 -->
    <div v-if="tab=='warmup'" class="card">
      <div class="field"><label>训练部位</label>
        <div class="opts">
          <span v-for="f in ['全身','上肢','下肢']" :key="f" :class="['opt',{on:wForm.focus==f}]" @click="wForm.focus=f">{{ f }}</span>
        </div>
      </div>
      <div class="field"><label>可用时间 (分钟)</label><input v-model.number="wForm.minutes" type="number" min="3" max="15" /></div>
      <button class="btn" @click="getWarmup" :disabled="wLoading">{{ wLoading ? '生成中...' : '🏃 生成热身方案' }}</button>
      <div v-if="wResult" class="result-box">{{ wResult }}</div>
    </div>

    <!-- 伤病预防 -->
    <div v-if="tab=='injury'" class="card">
      <div class="field"><label>身体部位</label>
        <div class="opts">
          <span v-for="p in ['下背','肩','膝','肘']" :key="p" :class="['opt',{on:iForm.part==p}]" @click="iForm.part=p">{{ p }}</span>
        </div>
      </div>
      <button class="btn" @click="getInjuryTips" :disabled="iLoading">{{ iLoading ? '加载中...' : '⚠️ 查看预防建议' }}</button>
      <div v-if="iResult" class="result-box">{{ iResult }}</div>
    </div>

    <!-- 睡眠 -->
    <div v-if="tab=='sleep'" class="card">
      <div class="row2">
        <div class="field"><label>平均睡眠 (小时)</label><input v-model.number="sForm.hours" type="number" step="0.5" /></div>
        <div class="field"><label>睡眠质量</label>
          <div class="opts">
            <span v-for="q in ['好','中等','差']" :key="q" :class="['opt',{on:sForm.quality==q}]" @click="sForm.quality=q">{{ q }}</span>
          </div>
        </div>
      </div>
      <button class="btn" @click="getSleepAdvice" :disabled="sLoading">{{ sLoading ? '加载中...' : '💤 获取睡眠建议' }}</button>
      <div v-if="sResult" class="result-box">{{ sResult }}</div>
    </div>
  </div>
</template>

<script>
import axios from 'axios'
export default {
  data() {
    return {
      tab: 'recovery',
      rForm: { sleep: 7, sore: 5, stress: 5, intensity: '中等' },
      rLoading: false, rResult: '',
      wForm: { focus: '全身', minutes: 8 },
      wLoading: false, wResult: '',
      iForm: { part: '下背' },
      iLoading: false, iResult: '',
      sForm: { hours: 7, quality: '中等' },
      sLoading: false, sResult: '',
    }
  },
  methods: {
    async assessRecovery() {
      this.rLoading = true
      try {
        const r = await axios.post('/api/chat', {
          message: `评估恢复：睡眠${this.rForm.sleep}h 酸痛${this.rForm.sore}/10 压力${this.rForm.stress}/10 上次强度${this.rForm.intensity}`,
          user_id: 'default_user'
        })
        this.rResult = r.data.reply
      } catch { this.rResult = '❌ 连接失败' }
      this.rLoading = false
    },
    async getWarmup() {
      this.wLoading = true
      try {
        const r = await axios.post('/api/chat', {
          message: `热身方案：${this.wForm.focus} ${this.wForm.minutes}分钟`,
          user_id: 'default_user'
        })
        this.wResult = r.data.reply
      } catch { this.wResult = '❌ 连接失败' }
      this.wLoading = false
    },
    async getInjuryTips() {
      this.iLoading = true
      try {
        const r = await axios.post('/api/chat', {
          message: `伤病预防：${this.iForm.part}部位预防建议`,
          user_id: 'default_user'
        })
        this.iResult = r.data.reply
      } catch { this.iResult = '❌ 连接失败' }
      this.iLoading = false
    },
    async getSleepAdvice() {
      this.sLoading = true
      try {
        const r = await axios.post('/api/chat', {
          message: `睡眠建议：平均${this.sForm.hours}h 质量${this.sForm.quality}`,
          user_id: 'default_user'
        })
        this.sResult = r.data.reply
      } catch { this.sResult = '❌ 连接失败' }
      this.sLoading = false
    },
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
.field { margin-bottom: 12px; }
.field label { font-size: 0.85rem; color: #aaa; margin-bottom: 4px; display: block; }
.field input { width: 100%; padding: 8px 10px; border-radius: 6px; border: 1px solid #333; background: #0a0a0a; color: #eee; outline: none; box-sizing: border-box; }
.row2 { display: flex; gap: 10px; }
.row2 .field { flex: 1; }
.opts { display: flex; gap: 6px; flex-wrap: wrap; }
.opt { padding: 6px 14px; border-radius: 6px; background: #1a1a2e; border: 1px solid #333; cursor: pointer; font-size: 0.9rem; }
.opt.on { border-color: #22c55e; background: #22c55e22; color: #22c55e; }
.btn { width: 100%; padding: 12px; border-radius: 8px; border: none; background: #22c55e; color: #000; font-weight: 600; cursor: pointer; font-size: 0.95rem; }
.btn:disabled { opacity: 0.4; }
.result-box { margin-top: 12px; padding: 12px; background: #1a1a2e; border-radius: 8px; font-size: 0.9rem; white-space: pre-wrap; line-height: 1.5; max-height: 500px; overflow-y: auto; }
</style>
