<template>
  <div class="min-h-[80vh] flex flex-col justify-center items-center py-10 px-4 sm:px-6 lg:px-8">
    <div class="max-w-md w-full space-y-6 bg-white/90 backdrop-blur-md p-8 sm:p-10 rounded-3xl border border-blue-200/80 shadow-xl shadow-blue-200/40">
      <!-- Header -->
      <div class="text-center">
        <div class="mx-auto w-14 h-14 rounded-2xl bg-gradient-to-tr from-indigo-600 via-blue-600 to-cyan-500 flex items-center justify-center text-white shadow-lg shadow-blue-400/30 mb-4">
          <ShieldAlert class="w-8 h-8" />
        </div>
        <h2 class="text-2xl sm:text-3xl font-black text-blue-950 tracking-tight">
          เข้าสู่ระบบ SMIV
        </h2>
        <p class="text-xs sm:text-sm text-slate-600 mt-1.5 leading-relaxed">
          Serious Mental Illness with High Risk to Violence<br/>
          เขตสุขภาพที่ 7 กระทรวงสาธารณสุข
        </p>
        <p class="text-[11px] text-blue-700 bg-blue-50 border border-blue-100 rounded-xl px-3 py-1.5 mt-3 font-medium">
          เพื่อคุ้มครองข้อมูลส่วนบุคคล (PDPA) กรุณาเข้าสู่ระบบก่อนดูข้อมูลรายเคส แก้ไข หรือดาวน์โหลดรายงาน
        </p>
      </div>

      <!-- Redirect notice if navigated from protected action -->
      <div
        v-if="redirectReason"
        class="p-3.5 rounded-xl bg-amber-50 border border-amber-200 text-amber-900 text-xs font-semibold flex items-center gap-2"
      >
        <Lock class="w-4 h-4 text-amber-600 shrink-0" />
        <span>กรุณาเข้าสู่ระบบเพื่อดำเนินการต่อ</span>
      </div>

      <!-- Current Login Status if already logged in -->
      <div
        v-if="isLoggedIn"
        class="p-4 rounded-2xl bg-indigo-50/70 border border-indigo-200 text-indigo-950 text-xs space-y-2.5"
      >
        <div class="flex items-center justify-between">
          <span class="font-bold text-indigo-900 flex items-center gap-1.5">
            <CheckCircle class="w-4 h-4 text-indigo-600" />
            เข้าสู่ระบบอยู่แล้ว
          </span>
        </div>
        <div>
          <div class="font-bold text-slate-900 text-sm">{{ currentUser.name }}</div>
          <div class="text-slate-500 text-[11px]">{{ currentUser.agency }}</div>
        </div>
        <div class="pt-1 flex gap-2">
          <NuxtLink
            :to="redirectPath"
            class="flex-1 py-1.5 px-3 rounded-lg text-xs font-bold text-white bg-blue-600 hover:bg-blue-700 text-center transition-colors shadow-xs"
          >
            ไปยังหน้าที่ต้องการ
          </NuxtLink>
          <button
            type="button"
            @click="logout"
            class="py-1.5 px-3 rounded-lg text-xs font-bold text-rose-700 bg-white border border-rose-200 hover:bg-rose-50 transition-colors"
          >
            ออกจากระบบ
          </button>
        </div>
      </div>

      <!-- Error message -->
      <div
        v-if="errorMessage"
        class="p-3.5 rounded-xl bg-rose-50 border border-rose-200 text-rose-800 text-xs font-semibold flex items-center gap-2"
      >
        <AlertCircle class="w-4 h-4 text-rose-600 shrink-0" />
        <span>{{ errorMessage }}</span>
      </div>

      <!-- Login Form (No hardcoded passwords) -->
      <form class="space-y-4" @submit.prevent="handleLogin">
        <div>
          <label class="block text-xs font-bold text-slate-700 uppercase tracking-wide mb-1">
            ชื่อผู้ใช้งาน (Username)
          </label>
          <div class="relative">
            <User class="w-4 h-4 text-slate-400 absolute left-3.5 top-3" />
            <input
              v-model="username"
              type="text"
              autocomplete="username"
              required
              placeholder="กรอกชื่อผู้ใช้งาน"
              class="w-full pl-10 pr-3.5 py-2.5 bg-blue-50/40 border border-blue-200 rounded-xl text-sm focus:ring-2 focus:ring-blue-500 focus:border-blue-500 font-medium"
            />
          </div>
        </div>

        <div>
          <label class="block text-xs font-bold text-slate-700 uppercase tracking-wide mb-1">
            รหัสผ่าน (Password)
          </label>
          <div class="relative">
            <Lock class="w-4 h-4 text-slate-400 absolute left-3.5 top-3" />
            <input
              v-model="password"
              type="password"
              autocomplete="current-password"
              required
              placeholder="กรอกรหัสผ่าน"
              class="w-full pl-10 pr-3.5 py-2.5 bg-blue-50/40 border border-blue-200 rounded-xl text-sm focus:ring-2 focus:ring-blue-500 focus:border-blue-500 font-medium"
            />
          </div>
        </div>

        <button
          type="submit"
          :disabled="loading"
          class="w-full py-3 px-4 rounded-xl text-sm font-bold text-white bg-gradient-to-r from-indigo-600 via-blue-600 to-cyan-500 hover:from-indigo-700 hover:to-cyan-600 active:scale-98 transition-all shadow-md shadow-blue-400/25 flex items-center justify-center gap-2 disabled:opacity-50"
        >
          <LogIn class="w-4 h-4" />
          <span>{{ loading ? 'กำลังเข้าสู่ระบบ...' : 'เข้าสู่ระบบ' }}</span>
        </button>
      </form>

      <!-- Conditional Demo Login Section (ONLY when Super Admin enables Demo Mode in /admin/users) -->
      <div v-if="demoLoginEnabled" class="pt-4 border-t border-amber-200 space-y-3">
        <div class="text-center">
          <span class="inline-flex items-center gap-1.5 text-[11px] font-bold px-2.5 py-1 rounded-full bg-amber-100 text-amber-900 border border-amber-300">
            โหมดทดสอบการเข้าสู่ระบบ (เปิดโดย Admin 07)
          </span>
        </div>

        <div class="grid grid-cols-1 gap-2">
          <button
            type="button"
            :disabled="loading"
            @click="handleDemoLogin('mhc')"
            class="w-full py-2 px-3 rounded-xl text-xs font-bold text-white bg-sky-600 hover:bg-sky-700 transition-colors disabled:opacity-50"
          >
            ทดสอบสิทธิ์ที่ 1: ศูนย์สุขภาพจิตที่ 7
          </button>
          <button
            type="button"
            :disabled="loading"
            @click="handleDemoLogin('psychiatric_hospital')"
            class="w-full py-2 px-3 rounded-xl text-xs font-bold text-white bg-purple-600 hover:bg-purple-700 transition-colors disabled:opacity-50"
          >
            ทดสอบสิทธิ์ที่ 2: รพจ.ขอนแก่น (Final Approve)
          </button>
          <button
            type="button"
            :disabled="loading"
            @click="handleDemoLogin('child_psychiatric')"
            class="w-full py-2 px-3 rounded-xl text-xs font-bold text-white bg-teal-600 hover:bg-teal-700 transition-colors disabled:opacity-50"
          >
            ทดสอบสิทธิ์ที่ 3: ส.เด็กอีสาน
          </button>
          <button
            type="button"
            :disabled="loading"
            @click="handleDemoLogin('admin')"
            class="w-full py-2 px-3 rounded-xl text-xs font-bold text-sky-200 bg-blue-950 hover:bg-blue-900 transition-colors disabled:opacity-50"
          >
            ทดสอบสิทธิ์ที่ 4: Admin 07 (Super Admin)
          </button>
        </div>
      </div>

      <div class="pt-4 border-t border-slate-100 text-center text-[11px] text-slate-500 leading-relaxed">
        หากยังไม่มีบัญชีผู้ใช้งานหรือลืมรหัสผ่าน<br/>
        กรุณาติดต่อผู้ดูแลระบบกลาง (Admin 07) เขตสุขภาพที่ 7
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { ShieldAlert, User, Lock, LogIn, CheckCircle, AlertCircle } from 'lucide-vue-next'
import { useAuth } from '~/composables/useAuth'

const route = useRoute()
const { isLoggedIn, currentUser, loginWithCredentials, setAuthSession, logout } = useAuth()

const username = ref('')
const password = ref('')
const loading = ref(false)
const errorMessage = ref('')
const demoLoginEnabled = ref(false)

const redirectPath = computed(() => {
  const red = route.query.redirect
  return typeof red === 'string' && red.startsWith('/') ? red : '/'
})
const redirectReason = computed(() => !!route.query.redirect)

const handleLogin = async () => {
  errorMessage.value = ''
  loading.value = true
  try {
    await loginWithCredentials(username.value.trim(), password.value)
    await navigateTo(redirectPath.value)
  } catch (e) {
    errorMessage.value = e?.data?.detail || e?.message || 'ชื่อผู้ใช้งานหรือรหัสผ่านไม่ถูกต้อง'
  } finally {
    loading.value = false
  }
}

const handleDemoLogin = async (role) => {
  errorMessage.value = ''
  loading.value = true
  try {
    const profile = await $fetch('/api/auth/demo-login', {
      method: 'POST',
      body: { role }
    })
    setAuthSession(profile)
    await navigateTo(redirectPath.value)
  } catch (e) {
    errorMessage.value = e?.data?.detail || e?.message || 'ไม่สามารถเข้าสู่ระบบทดสอบได้'
  } finally {
    loading.value = false
  }
}

onMounted(async () => {
  try {
    const res = await $fetch('/api/auth/demo-mode')
    demoLoginEnabled.value = !!res?.demo_login_enabled
  } catch {
    demoLoginEnabled.value = false
  }
})
</script>
