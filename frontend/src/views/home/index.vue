<template>
  <div class="home-page">
    <section class="welcome">
      <div class="welcome-content">
        <div class="eyebrow"><span class="dot"></span> LAB WORKSPACE</div>
        <h1>{{ greeting }}，{{ userInfo?.name || userInfo?.username || '用户' }}</h1>
        <p>欢迎使用智能实验室预约系统，轻松管理实验空间与预约。</p>
        <div class="welcome-meta">
          <span><el-icon><Calendar /></el-icon>{{ today }}</span>
          <span><el-icon><User /></el-icon>{{ isAdmin ? '管理员' : '学生' }}</span>
        </div>
        <div class="welcome-actions">
          <el-button class="primary-action" @click="go(isAdmin ? '/audit-reservation' : '/lablist')">
            {{ isAdmin ? '管理预约' : '浏览实验室' }} <el-icon class="arrow"><ArrowRight /></el-icon>
          </el-button>
          <el-button class="secondary-action" @click="go('/ai-chat')">智能助手</el-button>
        </div>
      </div>
      <div class="welcome-art" aria-hidden="true">
        <div class="orbit orbit-one"></div><div class="orbit orbit-two"></div>
        <div class="art-icon"><el-icon><Monitor /></el-icon></div>
      </div>
    </section>

    <div class="section-heading">
      <div><h2>数据概览</h2><p>当前系统与预约数据</p></div>
      <el-button text :loading="loading" @click="loadStats"><el-icon class="arrow"><Refresh /></el-icon> 刷新</el-button>
    </div>
    <div class="stats-grid">
      <article v-for="card in stats" :key="card.key" class="stat-card">
        <div class="stat-icon" :class="card.color"><el-icon><component :is="card.icon" /></el-icon></div>
        <div><div class="stat-label">{{ card.label }}</div><div class="stat-value">{{ counts[card.key] ?? '—' }}</div></div>
      </article>
    </div>
    <p v-if="failed" class="notice">部分数据加载失败，请点击刷新重试。</p>

    <div class="middle-grid">
      <section class="panel">
        <div class="panel-heading"><h2>快捷入口</h2><p>常用功能，一键直达</p></div>
        <div class="quick-grid">
          <button v-for="entry in entries" :key="entry.path" class="quick-item" @click="go(entry.path)">
            <span class="quick-icon"><el-icon><component :is="entry.icon" /></el-icon></span>
            <span>{{ entry.label }}</span><el-icon class="quick-arrow"><ArrowRight /></el-icon>
          </button>
        </div>
      </section>
      <section class="assistant-panel">
        <div class="assistant-icon"><el-icon><ChatDotRound /></el-icon></div>
        <h2>智能助手</h2>
        <p>查询实验室信息、了解预约流程，或获取预约协助。</p>
        <el-button type="primary" @click="go('/ai-chat')">进入对话 <el-icon class="arrow"><ArrowRight /></el-icon></el-button>
      </section>
    </div>

    <section class="panel recent-panel">
      <div class="section-heading recent-heading">
        <div><h2>最近预约</h2><p>{{ isAdmin ? '系统最近的预约记录' : '您的最近预约记录' }}</p></div>
        <el-button text type="primary" @click="go(isAdmin ? '/audit-reservation' : '/my-reservation')">
          查看全部 <el-icon class="arrow"><ArrowRight /></el-icon>
        </el-button>
      </div>
      <el-table v-loading="loading" :data="recent" empty-text="暂无预约记录" style="width: 100%">
        <el-table-column prop="labName" label="实验室" min-width="130" />
        <el-table-column prop="equipmentName" label="设备" min-width="120">
          <template #default="{ row }">{{ row.equipmentName || '—' }}</template>
        </el-table-column>
        <el-table-column v-if="isAdmin" prop="userName" label="预约人" min-width="100" />
        <el-table-column prop="date" label="日期" min-width="110" />
        <el-table-column label="时间段" min-width="135">
          <template #default="{ row }">{{ row.startTime }} – {{ row.endTime }}</template>
        </el-table-column>
        <el-table-column label="状态" min-width="95">
          <template #default="{ row }">
            <el-tag :type="statusInfo(row.status).type">{{ statusInfo(row.status).label }}</el-tag>
          </template>
        </el-table-column>
      </el-table>
    </section>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ArrowRight, Calendar, ChatDotRound, Checked, House, Monitor, OfficeBuilding, Refresh, Setting, User } from '@element-plus/icons-vue'
import { useUser } from '@/utils/user'
import { reqGetLabList } from '@/api/lab'
import { reqGetEquipmentList } from '@/api/equi'
import { reqGetReservationPageList } from '@/api/reservation'
import type { ReservationResponseData } from '@/api/reservation/type'

const router = useRouter()
const { userInfo } = useUser()
const isAdmin = computed(() => userInfo.value?.role === 'admin')
const now = ref(new Date())
const greeting = computed(() => {
  const hour = now.value.getHours()
  return hour < 6 ? '凌晨好' : hour < 12 ? '早上好' : hour < 18 ? '下午好' : '晚上好'
})
const today = computed(() => now.value.toLocaleDateString('zh-CN', {
  year: 'numeric', month: 'long', day: 'numeric', weekday: 'long'
}))
const go = (path: string) => router.push(path)
const entries = computed(() => isAdmin.value ? [
  { label: '实验室管理', path: '/lab', icon: House },
  { label: '设备管理', path: '/equi', icon: Setting },
  { label: '预约管理', path: '/audit-reservation', icon: Checked },
  { label: '用户管理', path: '/user', icon: User }
] : [
  { label: '实验室列表', path: '/lablist', icon: OfficeBuilding },
  { label: '我的预约', path: '/my-reservation', icon: Checked },
  { label: '智能助手', path: '/ai-chat', icon: ChatDotRound },
  { label: '个人信息', path: '/profile', icon: User }
])
type StatKey = 'labs' | 'equipment' | 'reservations' | 'pending' | 'approved'
const counts = ref<Record<StatKey, number | null>>({
  labs: null, equipment: null, reservations: null, pending: null, approved: null
})
const stats = computed(() => [
  { key: 'labs' as const, label: isAdmin.value ? '实验室总数' : '开放实验室', icon: OfficeBuilding, color: 'blue' },
  isAdmin.value
    ? { key: 'equipment' as const, label: '设备总数', icon: Monitor, color: 'purple' }
    : { key: 'approved' as const, label: '已通过预约', icon: Checked, color: 'green' },
  { key: 'reservations' as const, label: isAdmin.value ? '预约总数' : '我的预约', icon: Calendar, color: 'teal' },
  { key: 'pending' as const, label: '待审核预约', icon: Refresh, color: 'orange' }
])
const recent = ref<ReservationResponseData[]>([])
const loading = ref(false)
const failed = ref(false)
const statusInfo = (status: number): { label: string; type: 'warning' | 'success' | 'danger' | 'info' } => {
  const items: Record<number, { label: string; type: 'warning' | 'success' | 'danger' | 'info' }> = {
    0: { label: '待审核', type: 'warning' },
    1: { label: '已通过', type: 'success' },
    2: { label: '已拒绝', type: 'danger' },
    3: { label: '已取消', type: 'info' }
  }
  return items[status] || { label: '未知', type: 'info' }
}
const loadStats = async () => {
  if (loading.value) return
  loading.value = true
  failed.value = false
  now.value = new Date()
  counts.value = { labs: null, equipment: null, reservations: null, pending: null, approved: null }
  recent.value = []
  const tasks: Promise<void>[] = []
  const run = (task: () => Promise<void>) => {
    tasks.push(task().catch(() => { failed.value = true }))
  }
  run(async () => {
    const res = await reqGetLabList({ page: 1, pageSize: 1, keywords: null, status: isAdmin.value ? null : 1 })
    if (res.code !== 200 || !res.data) throw new Error('实验室查询失败')
    counts.value.labs = res.data.total
  })
  run(async () => {
    const res = await reqGetReservationPageList({ page: 1, pageSize: 5, status: null })
    if (res.code !== 200 || !res.data) throw new Error('预约查询失败')
    counts.value.reservations = res.data.total
    recent.value = res.data.list
  })
  run(async () => {
    const res = await reqGetReservationPageList({ page: 1, pageSize: 1, status: 0 })
    if (res.code !== 200 || !res.data) throw new Error('待审核查询失败')
    counts.value.pending = res.data.total
  })
  if (isAdmin.value) {
    run(async () => {
      const res = await reqGetEquipmentList({ page: 1, pageSize: 1, keywords: null, labId: null })
      if (res.code !== 200 || !res.data) throw new Error('设备查询失败')
      counts.value.equipment = res.data.total
    })
  } else {
    run(async () => {
      const res = await reqGetReservationPageList({ page: 1, pageSize: 1, status: 1 })
      if (res.code !== 200 || !res.data) throw new Error('已通过查询失败')
      counts.value.approved = res.data.total
    })
  }
  await Promise.all(tasks)
  loading.value = false
}
onMounted(loadStats)
</script>

<style scoped>
.home-page { max-width: 1440px; margin: 0 auto; padding: 4px 2px 24px; color: #26354a; }
.welcome { position: relative; overflow: hidden; border-radius: 18px; background: linear-gradient(115deg, #164a9a 0%, #216dcc 57%, #3699de 100%); color: white; padding: 30px 36px; min-height: 210px; box-shadow: 0 8px 24px #216dcc25; }
.welcome-content { position: relative; z-index: 1; }
.eyebrow { font-size: 11px; font-weight: 700; letter-spacing: 2px; color: #cde6ff; display: flex; align-items: center; gap: 8px; }
.dot { width: 7px; height: 7px; border-radius: 50%; background: #a5e2ff; }
h1 { font-size: clamp(25px, 3vw, 38px); margin: 13px 0 8px; line-height: 1.25; }
.welcome p { margin: 0; color: #e0eeff; line-height: 1.6; }
.welcome-meta, .welcome-actions { display: flex; align-items: center; flex-wrap: wrap; gap: 14px; margin-top: 16px; }
.welcome-meta span { display: inline-flex; align-items: center; gap: 6px; color: #dfedff; font-size: 13px; }
.welcome-actions { gap: 10px; }
.primary-action { color: #195ab4; border-color: white; background: white; font-weight: 600; }
.secondary-action { color: white; border-color: #ffffff80; background: #ffffff16; }
.arrow { margin-left: 5px; }
.welcome-art { position: absolute; right: 4%; top: 50%; width: 230px; height: 230px; transform: translateY(-50%); opacity: .7; display: grid; place-items: center; }
.orbit { position: absolute; border: 1px solid #ffffff50; border-radius: 50%; }
.orbit-one { inset: 8px; } .orbit-two { inset: 35px; }
.art-icon { width: 84px; height: 84px; border-radius: 24px; background: #ffffff20; display: grid; place-items: center; font-size: 44px; transform: rotate(-8deg); border: 1px solid #ffffff55; }
.section-heading { display: flex; justify-content: space-between; align-items: center; margin: 25px 0 14px; }
h2 { margin: 0; font-size: 19px; color: #23354c; }
.section-heading p, .panel-heading p { margin: 5px 0 0; color: #78869a; font-size: 13px; }
.stats-grid { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 14px; }
.stat-card, .panel { background: #fff; border: 1px solid #e5eaf1; border-radius: 14px; box-shadow: 0 3px 12px #243e6010; }
.stat-card { display: flex; align-items: center; gap: 14px; padding: 20px 16px; }
.stat-icon, .quick-icon, .assistant-icon { display: grid; place-items: center; flex-shrink: 0; }
.stat-icon { width: 46px; height: 46px; border-radius: 13px; font-size: 24px; }
.blue { color: #2774cf; background: #e8f2ff; } .purple { color: #8054c9; background: #f0eaff; }
.green { color: #21956a; background: #e5f7ef; } .teal { color: #168d98; background: #e3f6f6; }
.orange { color: #b87515; background: #fff1d9; }
.stat-label { color: #64748b; font-size: 13px; } .stat-value { font-size: 27px; line-height: 1.3; font-weight: 700; color: #20324a; }
.notice { color: #a66a17; font-size: 13px; }
.middle-grid { display: grid; grid-template-columns: 1.65fr 1fr; gap: 16px; margin-top: 20px; }
.panel, .assistant-panel { padding: 20px; }
.quick-grid { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 10px; margin-top: 17px; }
.quick-item { display: flex; align-items: center; gap: 10px; padding: 10px; border: 1px solid #e7edf4; background: #f9fbfe; border-radius: 10px; color: #33465c; font: inherit; font-size: 14px; cursor: pointer; text-align: left; }
.quick-item:hover { border-color: #8abaff; background: #eff6ff; }
.quick-icon { width: 32px; height: 32px; border-radius: 9px; color: #2672ca; background: #e6f0ff; font-size: 18px; }
.quick-arrow { margin-left: auto; color: #8294ab; }
.assistant-panel { border-radius: 14px; background: linear-gradient(135deg, #edf5ff, #f3f8ff); border: 1px solid #d6e7ff; }
.assistant-icon { width: 38px; height: 38px; border-radius: 11px; background: #dceaff; color: #256ac2; font-size: 21px; margin-bottom: 10px; }
.assistant-panel p { color: #60748e; font-size: 14px; line-height: 1.6; margin: 8px 0 14px; }
.recent-panel { margin-top: 20px; } .recent-heading { margin: 0 0 14px; }
@media (max-width: 1100px) { .stats-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
@media (max-width: 800px) { .middle-grid { grid-template-columns: 1fr; } .welcome-art { display: none; } .welcome { padding: 24px; } }
@media (max-width: 480px) { .stats-grid, .quick-grid { grid-template-columns: 1fr; } .panel, .assistant-panel { padding: 14px; } }
</style>
