import { createWebHistory, createRouter } from 'vue-router'
import ChatView from '../components/ChatView.vue'
import WorkoutPlanner from '../components/WorkoutPlanner.vue'
import NutritionCalculator from '../components/NutritionCalculator.vue'
import ProgressTracking from '../components/ProgressTracking.vue'
import HealthRecovery from '../components/HealthRecovery.vue'

const routes = [
  { path: '/', name: 'chat', component: ChatView, meta: { title: 'AI 对话', icon: '💬' } },
  { path: '/workout', name: 'workout', component: WorkoutPlanner, meta: { title: '训练计划', icon: '🎯' } },
  { path: '/nutrition', name: 'nutrition', component: NutritionCalculator, meta: { title: '营养计算', icon: '🥩' } },
  { path: '/progress', name: 'progress', component: ProgressTracking, meta: { title: '进度追踪', icon: '📊' } },
  { path: '/health', name: 'health', component: HealthRecovery, meta: { title: '健康顾问', icon: '💚' } },
]

export default createRouter({ history: createWebHistory(), routes })
