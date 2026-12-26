<template>
  <header class="bg-white/75 backdrop-blur-xl border-b border-white/80 sticky top-0 z-40 transition-all shadow-[0_4px_24px_-6px_rgba(37,99,235,0.10)]">
    <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
      <div class="flex justify-between items-center h-16">
        <!-- Logo & App Title -->
        <div class="flex items-center gap-3">
          <NuxtLink to="/" class="flex items-center gap-3 group">
            <div class="w-10 h-10 rounded-xl bg-gradient-to-tr from-indigo-600 via-blue-600 to-cyan-500 flex items-center justify-center text-white shadow-lg shadow-blue-500/30 group-hover:scale-105 group-hover:shadow-blue-500/40 transition-all duration-200">
              <ShieldAlert class="w-5 h-5" />
            </div>
            <div>
              <div class="flex items-center gap-2">
                <span class="font-black text-lg text-blue-950 tracking-tight group-hover:text-blue-600 transition-colors">SMIV</span>
                <span class="text-[10px] font-extrabold px-2 py-0.5 rounded-full bg-blue-50 text-blue-700 border border-blue-100">
                  v1.0
                </span>
                <span class="hidden md:inline-flex items-center gap-1.5 text-[11px] font-semibold px-2 py-0.5 rounded-full bg-emerald-50 text-emerald-700 border border-emerald-200">
                  <span class="w-1.5 h-1.5 rounded-full bg-emerald-500 animate-pulse"></span>
                  ระบบออนไลน์ &bull; เขตสุขภาพที่ 7
                </span>
              </div>
              <p class="text-xs text-slate-500 leading-none mt-0.5">Serious Mental Illness with High Risk to Violence</p>
            </div>
          </NuxtLink>
        </div>

        <!-- Navigation Links & User Profile -->
        <div class="flex items-center gap-2 sm:gap-3">
          <nav class="flex items-center gap-1 sm:gap-2">
            <NuxtLink
              to="/"
              class="px-3 py-2 rounded-xl text-sm font-semibold transition-all flex items-center gap-1.5"
              :class="$route.path === '/' ? 'bg-blue-50 text-blue-700 border border-blue-100 shadow-xs' : 'text-slate-600 hover:text-blue-800 hover:bg-blue-50/60'"
            >
              <LayoutDashboard class="w-4 h-4" />
              <span class="hidden sm:inline">แดชบอร์ด</span>
            </NuxtLink>

            <NuxtLink
              to="/incidents"
              class="px-3 py-2 rounded-xl text-sm font-semibold transition-all flex items-center gap-1.5"
              :class="$route.path.startsWith('/incidents') && $route.path !== '/incidents/new' ? 'bg-blue-50 text-blue-700 border border-blue-100 shadow-xs' : 'text-slate-600 hover:text-blue-800 hover:bg-blue-50/60'"
            >
              <FileSpreadsheet class="w-4 h-4" />
              <span class="hidden sm:inline">รายการเหตุการณ์</span>
            </NuxtLink>

            <!-- จัดการผู้ใช้ (เฉพาะ Admin 07) -->
            <NuxtLink
              v-if="isAdmin"
              to="/admin/users"
              class="px-3 py-2 rounded-xl text-sm font-semibold transition-all flex items-center gap-1.5"
              :class="$route.path.startsWith('/admin/users') ? 'bg-blue-950 text-sky-200 shadow-xs' : 'text-slate-600 hover:text-blue-800 hover:bg-blue-50/60'"
            >
              <Users class="w-4 h-4" />
              <span class="hidden sm:inline">จัดการผู้ใช้</span>
            </NuxtLink>

            <!-- บันทึกใหม่ (ทุกสิทธิ์ที่ Login แล้ว) -->
            <NuxtLink
              v-if="isLoggedIn"
              to="/incidents/new"
              class="px-3 py-2 rounded-xl text-sm font-bold text-white bg-gradient-to-r from-blue-600 to-sky-500 hover:from-blue-700 hover:to-sky-600 active:scale-98 transition-all shadow-sm shadow-blue-400/25 flex items-center gap-1.5"
            >
              <PlusCircle class="w-4 h-4" />
              <span>บันทึกใหม่</span>
            </NuxtLink>
            <NuxtLink
              v-else-if="!isLoggedIn"
              to="/login?redirect=/incidents/new"
              class="px-3 py-2 rounded-xl text-sm font-semibold text-slate-700 hover:text-indigo-600 hover:bg-slate-100/70 transition-all flex items-center gap-1.5"
              title="เข้าสู่ระบบเพื่อบันทึกเหตุการณ์ใหม่"
            >
              <Lock class="w-3.5 h-3.5 text-slate-400" />
              <span class="hidden sm:inline">บันทึกใหม่</span>
            </NuxtLink>
          </nav>

          <!-- Vertical Divider -->
          <div class="h-6 w-px bg-slate-200 hidden sm:block"></div>

          <!-- Auth Section -->
          <!-- CASE 1: NOT LOGGED IN (GUEST) -->
          <div v-if="!isLoggedIn" class="flex items-center gap-2">
            <NuxtLink
              to="/login"
              class="group relative flex items-center gap-2 px-3.5 py-1.5 rounded-xl font-bold text-xs sm:text-sm text-white bg-gradient-to-r from-blue-600 via-sky-500 to-cyan-500 hover:from-blue-700 hover:to-sky-600 shadow-sm shadow-blue-400/25 active:scale-98 transition-all"
              title="คลิกเพื่อเข้าสู่ระบบ SMIV"
            >
              <LogIn class="w-4 h-4" />
              <span>เข้าสู่ระบบ</span>
              <ChevronRight class="w-3.5 h-3.5 text-white/70 group-hover:translate-x-0.5 transition-transform" />
            </NuxtLink>
          </div>

          <!-- CASE 2: LOGGED IN (SHOW ACTIVE USER + LOGOUT BUTTON) -->
          <div v-else class="flex items-center gap-2">
            <!-- User Status Pill (Display only - locked to logged-in user) -->
            <div
              class="flex items-center gap-2 px-3 py-1.5 rounded-xl border text-left shadow-xs"
              :class="isAdmin
                ? 'bg-slate-900 border-slate-700 text-white'
                : (isChildPsych ? 'bg-teal-50/90 border-teal-200 text-teal-950' : (isPsychHospital ? 'bg-purple-50/90 border-purple-200 text-purple-950' : 'bg-sky-50/90 border-sky-200 text-sky-950'))"
            >
              <div
                class="w-7 h-7 rounded-lg flex items-center justify-center text-white text-xs font-bold bg-gradient-to-tr shadow-xs"
                :class="currentUser.avatarColor"
              >
                <Activity v-if="isStep2Verifier" class="w-3.5 h-3.5" />
                <Building2 v-else class="w-3.5 h-3.5" />
              </div>

              <div class="flex flex-col">
                <div class="flex items-center gap-1.5">
                  <span
                    class="text-[10px] font-black uppercase px-1.5 py-0.2 rounded-md"
                    :class="isAdmin
                      ? 'bg-amber-400/20 text-amber-300'
                      : (isChildPsych ? 'bg-teal-200/90 text-teal-800' : (isPsychHospital ? 'bg-purple-200/90 text-purple-800' : 'bg-sky-200/90 text-sky-800'))"
                  >
                    {{ isAdmin ? 'Admin 07' : 'Step ' + currentUser.step }}
                  </span>
                  <span class="text-xs font-bold leading-tight">{{ currentUser.name }}</span>
                </div>
                <span class="text-[10px] leading-none mt-0.5" :class="isAdmin ? 'text-slate-300' : 'text-slate-500'">{{ currentUser.agency }}</span>
              </div>
            </div>

            <!-- Logout Button -->
            <button
              type="button"
              @click="handleLogout"
              class="flex items-center gap-1 px-2.5 py-1.5 rounded-xl border border-rose-200 bg-rose-50/60 hover:bg-rose-100/80 text-rose-700 text-xs font-bold transition-all shadow-xs active:scale-98"
              title="ออกจากระบบ"
            >
              <LogOut class="w-3.5 h-3.5 text-rose-600" />
              <span class="hidden md:inline">ออกจากระบบ</span>
            </button>
          </div>
        </div>
      </div>
    </div>
  </header>
</template>

<script setup>
import { onMounted } from 'vue'
import {
  ShieldAlert,
  LayoutDashboard,
  FileSpreadsheet,
  PlusCircle,
  Building2,
  Activity,
  ChevronRight,
  LogIn,
  LogOut,
  Lock,
  Users
} from 'lucide-vue-next'
import { useAuth } from '~/composables/useAuth'

const {
  isLoggedIn,
  currentUser,
  isMHC,
  isPsychHospital,
  isChildPsych,
  isAdmin,
  isStep2Verifier,
  logout,
  initAuth
} = useAuth()

const handleLogout = () => {
  if (confirm('คุณต้องการออกจากระบบหรือไม่?')) {
    logout()
    navigateTo('/')
  }
}

onMounted(() => {
  initAuth()
})
</script>
