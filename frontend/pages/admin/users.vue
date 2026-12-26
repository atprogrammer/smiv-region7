<template>
  <div class="space-y-6">
    <!-- Non-Admin Guard -->
    <div v-if="!isAdmin" class="glass-card p-10 text-center max-w-xl mx-auto mt-10">
      <div class="w-14 h-14 mx-auto rounded-2xl bg-gradient-to-tr from-rose-500 to-pink-500 text-white flex items-center justify-center shadow-lg shadow-rose-500/25 mb-4">
        <Lock class="w-7 h-7" />
      </div>
      <h2 class="text-xl font-black text-slate-900">สงวนสิทธิ์เฉพาะผู้ดูแลระบบ (Admin 07)</h2>
      <p class="text-sm text-slate-500 mt-2">
        หน้านี้ใช้สำหรับเพิ่ม แก้ไข เปลี่ยนรหัสผ่าน และจัดการบัญชีผู้เข้าใช้งานระบบ SMIV ทั้งหมด
      </p>
      <NuxtLink
        to="/login?redirect=/admin/users"
        class="mt-5 inline-flex items-center gap-2 px-5 py-2.5 rounded-xl bg-gradient-to-r from-blue-600 to-cyan-500 text-white text-sm font-bold shadow-md shadow-blue-500/25 hover:from-blue-700 hover:to-cyan-600 transition-all"
      >
        <LogIn class="w-4 h-4" />
        <span>เข้าสู่ระบบด้วยสิทธิ์ Admin 07</span>
      </NuxtLink>
    </div>

    <!-- Admin User Management Console -->
    <template v-else>
      <!-- Aurora Hero Header -->
      <div class="relative overflow-hidden hero-aurora text-white p-6 sm:p-7 rounded-3xl border border-white/25 shadow-[0_20px_50px_-15px_rgba(37,99,235,0.38)]">
        <div class="absolute -right-16 -top-16 w-72 h-72 bg-cyan-300/25 rounded-full blur-3xl pointer-events-none"></div>
        <div class="relative z-10 flex flex-col md:flex-row md:items-center justify-between gap-4">
          <div>
            <div class="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-white/20 border border-white/30 text-xs font-bold mb-2">
              <Shield class="w-3.5 h-3.5" />
              <span>Super Admin Console &bull; Admin 07</span>
            </div>
            <h1 class="text-2xl sm:text-3xl font-black tracking-tight">
              จัดการผู้เข้าใช้งานระบบ (User Management)
            </h1>
            <p class="text-sm text-sky-50/90 mt-1">
              เพิ่ม แก้ไข เปลี่ยนสิทธิ์ รีเซ็ตรหัสผ่าน เปิด/ปิดการใช้งาน และลบบัญชีผู้ใช้ของทั้ง 3 หน่วยงาน
            </p>
          </div>
          <button
            type="button"
            @click="openCreateModal"
            class="px-5 py-2.5 rounded-xl bg-white hover:bg-blue-50 text-blue-700 text-sm font-extrabold shadow-md shadow-blue-900/15 flex items-center gap-2 w-fit transition-all"
          >
            <UserPlus class="w-4 h-4 text-blue-600" />
            <span>เพิ่มผู้ใช้งานใหม่</span>
          </button>
        </div>
      </div>

      <!-- Toast -->
      <div
        v-if="toastMessage"
        class="p-4 rounded-2xl bg-emerald-50 border border-emerald-200 text-emerald-900 text-sm font-semibold flex items-center justify-between shadow-sm"
      >
        <div class="flex items-center gap-2">
          <CheckCircle class="w-5 h-5 text-emerald-600" />
          <span>{{ toastMessage }}</span>
        </div>
        <button @click="toastMessage = ''" class="text-xs font-bold text-emerald-700 hover:text-emerald-900">ปิด</button>
      </div>

      <!-- Demo / Test Login Mode Toggle Card -->
      <div
        class="glass-card p-5 flex flex-col sm:flex-row sm:items-center justify-between gap-4 border"
        :class="demoLoginEnabled ? 'border-amber-300 bg-amber-50/70' : 'border-emerald-200/80'"
      >
        <div class="flex items-start gap-3">
          <div
            class="w-10 h-10 rounded-xl flex items-center justify-center text-white shrink-0 shadow-md"
            :class="demoLoginEnabled ? 'bg-gradient-to-tr from-amber-500 to-orange-500 shadow-amber-500/25' : 'bg-gradient-to-tr from-emerald-500 to-teal-500 shadow-emerald-500/25'"
          >
            <Shield class="w-5 h-5" />
          </div>
          <div>
            <div class="flex items-center gap-2 flex-wrap">
              <h3 class="font-extrabold text-slate-900 text-sm sm:text-base">
                โหมดทดสอบการเข้าสู่ระบบ (Test / Demo Login)
              </h3>
              <span
                class="text-[11px] font-bold px-2.5 py-0.5 rounded-full border"
                :class="demoLoginEnabled ? 'bg-amber-100 text-amber-900 border-amber-300' : 'bg-emerald-100 text-emerald-800 border-emerald-200'"
              >
                {{ demoLoginEnabled ? 'เปิดอยู่ (แสดงปุ่มทดสอบบนหน้า Login)' : 'ปิดอยู่ (โหมดใช้งานจริง — ปลอดภัย)' }}
              </span>
            </div>
            <p class="text-xs text-slate-600 mt-0.5">
              {{ demoLoginEnabled
                ? 'หน้าเข้าสู่ระบบกำลังแสดงปุ่มคลิกเข้าใช้งาน 4 สิทธิ์สำหรับทดสอบ (ไม่ฝังรหัสผ่านในหน้าเว็บ) ควรปิดเมื่อใช้งานจริง'
                : 'ซ่อนปุ่มทดสอบและบล็อก API ทดสอบการเข้าสู่ระบบทั้งหมด (403) ผู้ใช้ต้องกรอก Username/Password จริงเท่านั้น' }}
            </p>
          </div>
        </div>
        <button
          type="button"
          :disabled="togglingDemo"
          @click="toggleDemoMode"
          class="px-4 py-2.5 rounded-xl text-xs font-extrabold shrink-0 transition-all shadow-sm disabled:opacity-50"
          :class="demoLoginEnabled
            ? 'bg-emerald-600 hover:bg-emerald-700 text-white'
            : 'bg-amber-500 hover:bg-amber-600 text-white'"
        >
          {{ togglingDemo ? 'กำลังบันทึก...' : (demoLoginEnabled ? 'ปิดโหมดทดสอบ (แนะนำ)' : 'เปิดโหมดทดสอบชั่วคราว') }}
        </button>
      </div>

      <!-- Summary KPI Strip -->
      <div class="grid grid-cols-2 lg:grid-cols-4 gap-4">
        <div class="glass-card p-4 flex items-center justify-between">
          <div>
            <div class="text-xs font-bold text-slate-500">ผู้ใช้ทั้งหมด</div>
            <div class="text-3xl font-black bg-clip-text text-transparent bg-gradient-to-r from-blue-700 to-indigo-600 mt-0.5">{{ users.length }}</div>
          </div>
          <div class="w-10 h-10 rounded-xl bg-gradient-to-tr from-blue-600 to-cyan-500 text-white flex items-center justify-center shadow-lg shadow-blue-500/25">
            <Users class="w-5 h-5" />
          </div>
        </div>
        <div class="glass-card p-4 flex items-center justify-between">
          <div>
            <div class="text-xs font-bold text-slate-500">เปิดใช้งาน</div>
            <div class="text-3xl font-black text-emerald-600 mt-0.5">{{ activeCount }}</div>
          </div>
          <div class="w-10 h-10 rounded-xl bg-gradient-to-tr from-emerald-500 to-teal-400 text-white flex items-center justify-center shadow-lg shadow-teal-500/25">
            <UserCheck class="w-5 h-5" />
          </div>
        </div>
        <div class="glass-card p-4 flex items-center justify-between">
          <div>
            <div class="text-xs font-bold text-slate-500">ปิดใช้งาน</div>
            <div class="text-3xl font-black text-rose-500 mt-0.5">{{ disabledCount }}</div>
          </div>
          <div class="w-10 h-10 rounded-xl bg-gradient-to-tr from-rose-500 to-pink-500 text-white flex items-center justify-center shadow-lg shadow-rose-500/25">
            <UserX class="w-5 h-5" />
          </div>
        </div>
        <div class="glass-card p-4 flex items-center justify-between">
          <div>
            <div class="text-xs font-bold text-slate-500">บัญชี รพจ. (Approve)</div>
            <div class="text-3xl font-black text-purple-600 mt-0.5">{{ psychCount }}</div>
          </div>
          <div class="w-10 h-10 rounded-xl bg-gradient-to-tr from-purple-600 to-indigo-600 text-white flex items-center justify-center shadow-lg shadow-purple-500/25">
            <BadgeCheck class="w-5 h-5" />
          </div>
        </div>
      </div>

      <!-- Filter Bar -->
      <div class="glass-card p-4 flex flex-col sm:flex-row gap-3 items-center">
        <div class="relative flex-1 w-full">
          <Search class="w-4 h-4 text-slate-400 absolute left-3.5 top-2.5" />
          <input
            v-model="searchQuery"
            type="text"
            placeholder="ค้นหา Username, ชื่อ-สกุล หรือหน่วยงาน..."
            class="w-full pl-10 pr-3.5 py-2 bg-white/90 border border-blue-200 rounded-xl text-sm focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
          />
        </div>
        <select
          v-model="roleFilter"
          class="w-full sm:w-auto px-3.5 py-2 bg-white/90 border border-blue-200 rounded-xl text-sm font-medium text-slate-700 focus:ring-2 focus:ring-blue-500"
        >
          <option value="">ทุกสิทธิ์การใช้งาน</option>
          <option value="mhc">ศูนย์สุขภาพจิตที่ 7</option>
          <option value="psychiatric_hospital">รพ.จิตเวชขอนแก่นฯ (Final Approve)</option>
          <option value="child_psychiatric">ส.เด็กอีสาน</option>
          <option value="admin">Admin 07 (ผู้ดูแลระบบ)</option>
        </select>
      </div>

      <!-- Users Table -->
      <div class="glass-card overflow-hidden">
        <div v-if="loading" class="py-16 text-center text-slate-400 text-sm">
          กำลังโหลดรายชื่อผู้ใช้งาน...
        </div>
        <div v-else class="overflow-x-auto">
          <table class="w-full text-left text-sm text-slate-700">
            <thead class="bg-blue-50/70 text-[11px] uppercase tracking-wider text-blue-900/70 border-b border-blue-100">
              <tr>
                <th class="px-5 py-3.5">Username</th>
                <th class="px-5 py-3.5">ชื่อ-สกุล / ตำแหน่ง</th>
                <th class="px-5 py-3.5">หน่วยงาน</th>
                <th class="px-5 py-3.5">สิทธิ์การใช้งาน</th>
                <th class="px-5 py-3.5 text-center">สถานะ</th>
                <th class="px-5 py-3.5 text-right">จัดการ</th>
              </tr>
            </thead>
            <tbody class="divide-y divide-slate-100">
              <tr
                v-for="u in filteredUsers"
                :key="u.id"
                class="hover:bg-blue-50/40 transition-colors"
              >
                <td class="px-5 py-3.5 font-mono font-bold text-blue-950 whitespace-nowrap">
                  {{ u.username }}
                  <span
                    v-if="u.username === currentUser.username"
                    class="ml-1.5 text-[10px] font-sans font-bold px-1.5 py-0.5 rounded-full bg-amber-100 text-amber-800 border border-amber-200"
                  >
                    บัญชีคุณ
                  </span>
                </td>
                <td class="px-5 py-3.5">
                  <div class="font-bold text-slate-900">{{ u.display_name }}</div>
                  <div class="text-xs text-slate-500">{{ u.position || '-' }}</div>
                </td>
                <td class="px-5 py-3.5 text-xs text-slate-600 max-w-xs">
                  {{ u.agency || '-' }}
                </td>
                <td class="px-5 py-3.5 whitespace-nowrap">
                  <span
                    class="inline-flex items-center px-2.5 py-1 rounded-full text-xs font-bold border"
                    :class="roleBadgeClass(u.role)"
                  >
                    {{ roleShortLabel(u.role) }}
                  </span>
                </td>
                <td class="px-5 py-3.5 text-center whitespace-nowrap">
                  <button
                    type="button"
                    :disabled="u.username === currentUser.username"
                    @click="toggleActive(u)"
                    class="px-2.5 py-1 rounded-full text-xs font-bold border transition-all disabled:opacity-60 disabled:cursor-not-allowed"
                    :class="u.is_active
                      ? 'bg-emerald-50 text-emerald-700 border-emerald-200 hover:bg-emerald-100'
                      : 'bg-rose-50 text-rose-700 border-rose-200 hover:bg-rose-100'"
                    :title="u.username === currentUser.username ? 'ไม่สามารถปิดบัญชีตัวเองได้' : 'คลิกเพื่อสลับสถานะเปิด/ปิดใช้งาน'"
                  >
                    {{ u.is_active ? '● เปิดใช้งาน' : '○ ปิดใช้งาน' }}
                  </button>
                </td>
                <td class="px-5 py-3.5 text-right whitespace-nowrap">
                  <div class="flex items-center justify-end gap-1.5">
                    <button
                      type="button"
                      @click="openEditModal(u)"
                      class="px-2.5 py-1.5 rounded-xl bg-blue-50 hover:bg-blue-100 text-blue-700 border border-blue-200/70 text-xs font-bold flex items-center gap-1 transition-colors"
                    >
                      <Edit class="w-3.5 h-3.5" />
                      <span>แก้ไข / รหัสผ่าน</span>
                    </button>
                    <button
                      v-if="u.username !== currentUser.username"
                      type="button"
                      @click="confirmDelete(u)"
                      class="px-2.5 py-1.5 rounded-xl bg-rose-50 hover:bg-rose-100 text-rose-600 border border-rose-200/70 text-xs font-bold flex items-center gap-1 transition-colors"
                    >
                      <Trash2 class="w-3.5 h-3.5" />
                      <span>ลบ</span>
                    </button>
                  </div>
                </td>
              </tr>
              <tr v-if="!filteredUsers.length">
                <td colspan="6" class="py-10 text-center text-slate-400 text-xs">
                  ไม่พบบัญชีผู้ใช้งานที่ตรงกับเงื่อนไขการค้นหา
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>

      <!-- Create / Edit User Modal -->
      <div
        v-if="isModalOpen"
        class="fixed inset-0 z-50 bg-slate-900/50 backdrop-blur-sm flex items-center justify-center p-4"
      >
        <div class="bg-white rounded-3xl max-w-lg w-full p-6 shadow-2xl border border-blue-100 space-y-4">
          <div class="flex items-center justify-between border-b border-slate-100 pb-3">
            <h3 class="font-black text-blue-950 text-lg flex items-center gap-2">
              <UserPlus v-if="!editingUser" class="w-5 h-5 text-blue-600" />
              <Edit v-else class="w-5 h-5 text-blue-600" />
              <span>{{ editingUser ? `แก้ไขผู้ใช้: ${editingUser.username}` : 'เพิ่มผู้ใช้งานใหม่' }}</span>
            </h3>
            <button @click="isModalOpen = false" class="text-slate-400 hover:text-slate-700 font-bold px-2">✕</button>
          </div>

          <div v-if="formError" class="p-3 rounded-xl bg-rose-50 border border-rose-200 text-rose-800 text-xs font-semibold">
            {{ formError }}
          </div>

          <form class="space-y-3 text-sm" @submit.prevent="handleSave">
            <div class="grid grid-cols-1 sm:grid-cols-2 gap-3">
              <div>
                <label class="block text-xs font-bold text-slate-700 mb-1">Username *</label>
                <input
                  v-model="form.username"
                  :disabled="!!editingUser"
                  type="text"
                  required
                  placeholder="เช่น nurse_kk1"
                  class="w-full px-3 py-2 border border-slate-300 rounded-xl font-mono text-sm disabled:bg-slate-100 disabled:text-slate-500"
                />
              </div>
              <div>
                <label class="block text-xs font-bold text-slate-700 mb-1">
                  {{ editingUser ? 'รหัสผ่านใหม่ (เว้นว่างถ้าไม่เปลี่ยน)' : 'รหัสผ่าน *' }}
                </label>
                <input
                  v-model="form.password"
                  :required="!editingUser"
                  type="password"
                  placeholder="อย่างน้อย 4 ตัวอักษร"
                  class="w-full px-3 py-2 border border-slate-300 rounded-xl text-sm"
                />
              </div>
            </div>

            <div>
              <label class="block text-xs font-bold text-slate-700 mb-1">สิทธิ์การใช้งาน *</label>
              <select
                v-model="form.role"
                @change="onRoleChange"
                class="w-full px-3 py-2 border border-slate-300 rounded-xl text-sm font-medium"
              >
                <option value="mhc">ศูนย์สุขภาพจิตที่ 7</option>
                <option value="psychiatric_hospital">รพ.จิตเวชขอนแก่นราชนครินทร์ (Final Approve)</option>
                <option value="child_psychiatric">ส.เด็กอีสาน</option>
                <option value="admin">Admin 07 (ผู้ดูแลระบบ)</option>
              </select>
            </div>

            <div>
              <label class="block text-xs font-bold text-slate-700 mb-1">ชื่อ-สกุล / ชื่อที่แสดง *</label>
              <input
                v-model="form.display_name"
                type="text"
                required
                placeholder="เช่น พญ.สมใจ รักดี"
                class="w-full px-3 py-2 border border-slate-300 rounded-xl text-sm"
              />
            </div>

            <div>
              <label class="block text-xs font-bold text-slate-700 mb-1">หน่วยงาน</label>
              <input
                v-model="form.agency"
                type="text"
                placeholder="ระบุหน่วยงาน"
                class="w-full px-3 py-2 border border-slate-300 rounded-xl text-sm"
              />
            </div>

            <div>
              <label class="block text-xs font-bold text-slate-700 mb-1">ตำแหน่ง</label>
              <input
                v-model="form.position"
                type="text"
                placeholder="เช่น พยาบาลวิชาชีพชำนาญการ"
                class="w-full px-3 py-2 border border-slate-300 rounded-xl text-sm"
              />
            </div>

            <label class="flex items-center gap-2 pt-1 text-xs font-bold text-slate-700 cursor-pointer">
              <input
                v-model="form.is_active"
                :disabled="editingUser && editingUser.username === currentUser.username"
                type="checkbox"
                class="w-4 h-4 rounded text-blue-600"
              />
              <span>เปิดใช้งานบัญชีนี้ (Active)</span>
            </label>

            <div class="pt-3 flex items-center justify-end gap-2 border-t border-slate-100">
              <button type="button" @click="isModalOpen = false" class="px-4 py-2 rounded-xl border border-slate-300 text-slate-700 text-xs font-bold hover:bg-slate-50">
                ยกเลิก
              </button>
              <button
                type="submit"
                :disabled="saving"
                class="px-5 py-2 rounded-xl bg-gradient-to-r from-blue-600 to-cyan-500 hover:from-blue-700 hover:to-cyan-600 text-white text-xs font-bold shadow-md shadow-blue-500/25 disabled:opacity-50"
              >
                {{ saving ? 'กำลังบันทึก...' : (editingUser ? 'บันทึกการแก้ไข' : 'สร้างบัญชีผู้ใช้') }}
              </button>
            </div>
          </form>
        </div>
      </div>
    </template>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch } from 'vue'
import {
  Users,
  UserPlus,
  UserCheck,
  UserX,
  BadgeCheck,
  Shield,
  Search,
  Edit,
  Trash2,
  Lock,
  LogIn,
  CheckCircle
} from 'lucide-vue-next'
import { useAuth } from '~/composables/useAuth'

const { isAdmin, token, currentUser } = useAuth()

const users = ref([])
const loading = ref(false)
const searchQuery = ref('')
const roleFilter = ref('')
const toastMessage = ref('')
const demoLoginEnabled = ref(false)
const togglingDemo = ref(false)

const fetchDemoMode = async () => {
  if (!isAdmin.value) return
  try {
    const res = await $fetch('/api/users/settings/demo-mode', { headers: authHeaders() })
    demoLoginEnabled.value = !!res?.demo_login_enabled
  } catch {
    demoLoginEnabled.value = false
  }
}

const toggleDemoMode = async () => {
  const nextState = !demoLoginEnabled.value
  if (nextState && !confirm('ยืนยันเปิดโหมดทดสอบการเข้าสู่ระบบบนหน้า Login?\n(แนะนำให้เปิดเฉพาะช่วงทดสอบ และปิดทันทีเมื่อใช้งานจริง)')) {
    return
  }
  togglingDemo.value = true
  try {
    const res = await $fetch('/api/users/settings/demo-mode', {
      method: 'PUT',
      headers: authHeaders(),
      body: { demo_login_enabled: nextState }
    })
    demoLoginEnabled.value = !!res?.demo_login_enabled
    toastMessage.value = demoLoginEnabled.value
      ? 'เปิดโหมดทดสอบการเข้าสู่ระบบแล้ว (แสดงปุ่มทดสอบ 4 สิทธิ์บนหน้า /login)'
      : 'ปิดโหมดทดสอบการเข้าสู่ระบบเรียบร้อยแล้ว (โหมดใช้งานจริง — ปลอดภัย)'
  } catch (e) {
    alert('เกิดข้อผิดพลาด: ' + (e.data?.detail || e.message))
  } finally {
    togglingDemo.value = false
  }
}

const isModalOpen = ref(false)
const editingUser = ref(null)
const saving = ref(false)
const formError = ref('')

const DEFAULT_AGENCIES = {
  mhc: 'ศูนย์สุขภาพจิตที่ 7 (ขอนแก่น)',
  psychiatric_hospital: 'โรงพยาบาลจิตเวชขอนแก่นราชนครินทร์',
  child_psychiatric: 'สถาบันสุขภาพจิตเด็กและวัยรุ่นภาคตะวันออกเฉียงเหนือ (ส.เด็กอีสาน)',
  admin: 'ผู้ดูแลระบบกลาง เขตสุขภาพที่ 7 (Admin 07)'
}

const form = ref({
  username: '',
  password: '',
  role: 'mhc',
  display_name: '',
  agency: DEFAULT_AGENCIES.mhc,
  position: '',
  is_active: true
})

const authHeaders = () => (token.value ? { Authorization: `Bearer ${token.value}` } : {})

const activeCount = computed(() => users.value.filter(u => u.is_active).length)
const disabledCount = computed(() => users.value.filter(u => !u.is_active).length)
const psychCount = computed(() => users.value.filter(u => u.role === 'psychiatric_hospital').length)

const filteredUsers = computed(() => {
  const q = searchQuery.value.trim().toLowerCase()
  return users.value.filter(u => {
    if (roleFilter.value && u.role !== roleFilter.value) return false
    if (!q) return true
    return (
      u.username.toLowerCase().includes(q) ||
      (u.display_name || '').toLowerCase().includes(q) ||
      (u.agency || '').toLowerCase().includes(q)
    )
  })
})

const roleShortLabel = (role) => {
  if (role === 'psychiatric_hospital') return 'รพจ.ขอนแก่น (Final Approve)'
  if (role === 'child_psychiatric') return 'ส.เด็กอีสาน'
  if (role === 'admin') return 'Admin 07'
  return 'ศูนย์สุขภาพจิตที่ 7'
}

const roleBadgeClass = (role) => {
  if (role === 'psychiatric_hospital') return 'bg-purple-50 text-purple-700 border-purple-200'
  if (role === 'child_psychiatric') return 'bg-teal-50 text-teal-700 border-teal-200'
  if (role === 'admin') return 'bg-blue-950 text-sky-200 border-blue-800'
  return 'bg-sky-50 text-sky-700 border-sky-200'
}

const fetchUsers = async () => {
  if (!isAdmin.value) return
  loading.value = true
  try {
    users.value = await $fetch('/api/users', { headers: authHeaders() })
  } catch (e) {
    alert('ไม่สามารถโหลดรายชื่อผู้ใช้งานได้: ' + (e.data?.detail || e.message))
  } finally {
    loading.value = false
  }
}

const openCreateModal = () => {
  editingUser.value = null
  formError.value = ''
  form.value = {
    username: '',
    password: '',
    role: 'mhc',
    display_name: '',
    agency: DEFAULT_AGENCIES.mhc,
    position: '',
    is_active: true
  }
  isModalOpen.value = true
}

const openEditModal = (u) => {
  editingUser.value = u
  formError.value = ''
  form.value = {
    username: u.username,
    password: '',
    role: u.role,
    display_name: u.display_name,
    agency: u.agency || '',
    position: u.position || '',
    is_active: u.is_active
  }
  isModalOpen.value = true
}

const onRoleChange = () => {
  if (!editingUser.value) {
    form.value.agency = DEFAULT_AGENCIES[form.value.role] || ''
  }
}

const handleSave = async () => {
  formError.value = ''
  saving.value = true
  try {
    if (editingUser.value) {
      await $fetch(`/api/users/${editingUser.value.id}`, {
        method: 'PUT',
        headers: authHeaders(),
        body: {
          role: form.value.role,
          display_name: form.value.display_name,
          agency: form.value.agency,
          position: form.value.position,
          is_active: form.value.is_active,
          password: form.value.password || undefined
        }
      })
      toastMessage.value = `อัปเดตข้อมูลผู้ใช้ ${editingUser.value.username} เรียบร้อยแล้ว`
    } else {
      await $fetch('/api/users', {
        method: 'POST',
        headers: authHeaders(),
        body: form.value
      })
      toastMessage.value = `เพิ่มผู้ใช้งาน ${form.value.username} เรียบร้อยแล้ว`
    }
    isModalOpen.value = false
    await fetchUsers()
  } catch (e) {
    formError.value = e.data?.detail || e.message
  } finally {
    saving.value = false
  }
}

const toggleActive = async (u) => {
  try {
    await $fetch(`/api/users/${u.id}`, {
      method: 'PUT',
      headers: authHeaders(),
      body: { is_active: !u.is_active }
    })
    toastMessage.value = `${!u.is_active ? 'เปิดใช้งาน' : 'ปิดใช้งาน'}บัญชี ${u.username} เรียบร้อยแล้ว`
    await fetchUsers()
  } catch (e) {
    alert('เกิดข้อผิดพลาด: ' + (e.data?.detail || e.message))
  }
}

const confirmDelete = async (u) => {
  if (!confirm(`ยืนยันการลบบัญชีผู้ใช้ '${u.username}' (${u.display_name}) ?`)) return
  try {
    await $fetch(`/api/users/${u.id}`, {
      method: 'DELETE',
      headers: authHeaders()
    })
    toastMessage.value = `ลบบัญชีผู้ใช้ ${u.username} เรียบร้อยแล้ว`
    await fetchUsers()
  } catch (e) {
    alert('เกิดข้อผิดพลาดในการลบ: ' + (e.data?.detail || e.message))
  }
}

onMounted(() => {
  fetchUsers()
  fetchDemoMode()
})

watch(isAdmin, (val) => {
  if (val && !users.value.length) fetchUsers()
  if (val) fetchDemoMode()
})
</script>
