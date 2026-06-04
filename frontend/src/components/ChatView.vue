<template>
  <div class="chat">
    <div class="chat-header">
      <h1>健身Agent</h1>
      <p>多Agent智能系统 · 6位专家在线</p>
    </div>
    <div class="msgs" ref="box">
      <div v-for="(m, i) in messages" :key="i" :class="['msg', m.role]">
        <div class="av" :style="m.role == 'user' ? {} : { background: agentColor(m.agent) }">
          {{ m.role == 'user' ? 'U' : agentIcon(m.agent) }}
        </div>
        <div class="bub-wrap">
          <div v-if="m.agent && m.role!='user'" class="agent-tag">{{ m.agent }}</div>
          <div class="bub"><pre>{{ m.content }}</pre></div>
        </div>
      </div>
      <div v-if="loading" class="msg agent">
        <div class="av" style="background: #555">A</div>
        <div class="bub"><span class="typing">思考中<span class="dot-anim">...</span></span></div>
      </div>
    </div>
    <div class="bar">
      <input v-model="input" @keyup.enter="send" placeholder="输入健身问题..." />
      <button @click="send" :disabled="loading || !input.trim()">发送</button>
    </div>
    <div class="tips">
      <span @click="q('帮我生成一个增肌训练计划，中级，健身房')">🏋️ 训练计划</span>
      <span @click="q('计算营养：70kg 175cm 25岁 男 中度运动 减脂')">🥩 计算营养</span>
      <span @click="q('记录今天练了胸肌 45分钟 RPE 7')">📝 记录训练</span>
      <span @click="q('推荐几个练背的动作')">🔍 动作查询</span>
      <span @click="q('我睡6小时 肌肉酸痛5分 压力4分 今天适合练吗')">🔄 恢复评估</span>
      <span @click="q('我的训练统计')">📊 训练统计</span>
    </div>
  </div>
</template>

<script>
import axios from 'axios'
export default {
  data() {
    return {
      input: '',
      messages: [{ role: 'agent', content: '你好！我是健身Agent多专家系统 🤖\n\n我是你的专属健身教练团队，6位专家随时为你服务：\n• 🏋️ 训练教练 — 制定计划、动作指导\n• 🥩 营养师 — 热量计算、食谱推荐\n• 📊 进度追踪 — 记录训练、分析趋势\n• 💚 健康顾问 — 恢复评估、伤病预防\n• 🧠 通用顾问 — 综合健身知识\n\n直接问我健身问题，我会自动分配合适的专家为你解答！', agent: '系统消息' }],
      loading: false,
    }
  },
  methods: {
    agentIcon(agent) {
      const icons = { '训练教练': '🏋️', '营养师': '🥩', '进度追踪': '📊', '健康顾问': '💚', '通用顾问': '🧠', '系统消息': '🤖' }
      return icons[agent] || '🤖'
    },
    agentColor(agent) {
      const colors = { '训练教练': '#1a4a2e', '营养师': '#4a3a1a', '进度追踪': '#1a2a4a', '健康顾问': '#1a3a3a', '通用顾问': '#2a2a2a', '系统消息': '#333' }
      return colors[agent] || '#1a1a2e'
    },
    q(t) { this.input = t; this.send() },
    async send() {
      if (!this.input.trim() || this.loading) return
      const msg = this.input
      this.messages.push({ role: 'user', content: msg })
      this.input = ''
      this.loading = true
      try {
        const r = await axios.post('/api/chat', { message: msg, user_id: 'default_user' })
        const agentUsed = r.data.agent_used || '通用顾问'
        this.messages.push({ role: 'agent', content: r.data.reply, agent: agentUsed })
      } catch (e) {
        this.messages.push({ role: 'agent', content: '❌ 后端连接失败，请确保 backend 已启动（python main.py）', agent: '系统消息' })
      }
      this.loading = false
      this.$nextTick(() => { this.$refs.box.scrollTop = this.$refs.box.scrollHeight })
    },
  },
}
</script>

<style scoped>
.chat { display: flex; flex-direction: column; height: 100vh; }
.chat-header { text-align: center; padding: 20px 16px 4px; }
.chat-header h1 { margin: 0; color: #22c55e; font-size: 1.5rem; }
.chat-header p { margin: 4px 0 0; color: #888; font-size: 0.8rem; }
.msgs { flex: 1; overflow-y: auto; padding: 12px 16px; display: flex; flex-direction: column; gap: 10px; }
.msg { display: flex; gap: 8px; max-width: 88%; }
.msg.user { align-self: flex-end; flex-direction: row-reverse; }
.av { width: 32px; height: 32px; border-radius: 50%; background: #1a1a2e; display: flex; align-items: center; justify-content: center; font-size: 0.85rem; flex-shrink: 0; }
.msg.user .av { background: #22c55e22; color: #22c55e; font-weight: 600; }
.bub-wrap { display: flex; flex-direction: column; gap: 2px; }
.agent-tag { font-size: 0.7rem; color: #22c55e; font-weight: 500; padding-left: 4px; }
.bub { background: #1a1a2e; padding: 10px 14px; border-radius: 12px; font-size: 0.9rem; line-height: 1.5; }
.bub pre { margin: 0; white-space: pre-wrap; font-family: inherit; font-size: 0.88rem; }
.msg.user .bub { background: #22c55e15; border: 1px solid #22c55e30; }
.typing { color: #888; }
@keyframes dot { 0%,20% { opacity: 0; } 50% { opacity: 1; } 100% { opacity: 0; } }
.dot-anim::after { content: '...'; animation: dot 1.5s infinite; }
.bar { display: flex; gap: 8px; padding: 10px 16px; border-top: 1px solid #222; }
.bar input { flex: 1; padding: 10px 14px; border-radius: 8px; border: 1px solid #333; background: #111; color: #eee; outline: none; font-size: 0.9rem; }
.bar input:focus { border-color: #22c55e; }
.bar button { padding: 10px 20px; border-radius: 8px; border: none; background: #22c55e; color: #000; font-weight: 600; cursor: pointer; }
.bar button:disabled { opacity: 0.4; }
.tips { display: flex; gap: 6px; padding: 0 16px 10px; flex-wrap: wrap; }
.tips span { padding: 4px 12px; border-radius: 16px; background: #1a1a2e; font-size: 0.75rem; color: #aaa; cursor: pointer; border: 1px solid #333; }
.tips span:hover { border-color: #22c55e; color: #22c55e; }
</style>
