<template>
  <div class="min-h-[80vh] flex flex-col justify-center items-center py-10 px-4 sm:px-6 lg:px-8">
    <div class="max-w-md w-full space-y-8 bg-white/90 backdrop-blur-md p-8 sm:p-10 rounded-3xl border border-blue-200/80 shadow-xl shadow-blue-200/40">
      <!-- Header -->
      <div class="text-center">
        <div class="mx-auto w-14 h-14 rounded-2xl bg-gradient-to-tr from-blue-600 via-sky-500 to-cyan-500 flex items-center justify-center text-white shadow-lg shadow-blue-400/30 mb-4">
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
          ทุกสิทธิ์ที่เข้าสู่ระบบสามารถดู นำเข้า คีย์ และแก้ไขได้ครบทุกข้อ 1–11 (ห้ามลบข้อมูลของหน่วยงานอื่น) &bull; Final Approve ก่อนส่งออก Word/PDF เฉพาะ รพจ.ขอนแก่น
        </p>
      </div>

      <!-- Redirect notice if navigated from protected action -->
      <div
        v-if="redirectReason"
        class="p-3.5 rounded-xl bg-amber-50 border border-amber-200 text-amber-900 text-xs font-semibold flex items-center gap-2"
      >
        <Lock class="w-4 h-4 text-amber-600 shrink-0" />
        <span>การเพิ่ม ลบ หรือแก้ไขข้อมูล ต้องผ่านการเข้าสู่ระบบก่อนเท่านั้น</span>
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
          <span class="px-2 py-0.5 rounded-full text-[10px] font-black bg-indigo-200/70 text-indigo-800">
            Step {{ currentUser.step }}
          </span>
        </div>
        <div>
          <div class="font-bold text-slate-900 text-sm">{{ currentUser.name }}</div>
          <div class="text-slate-500 text-[11px]">{{ currentUser.agency }}</div>
        </div>
        <div class="pt-1 flex gap-2">
          <NuxtLink
            :to="redirectPath"
            class="flex-1 py-1.5 px-3 rounded-lg text-xs font-bold text-white bg-indigo-600 hover:bg-indigo-700 text-center transition-colors shadow-xs"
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

      <!-- Login Form -->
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
              required
              placeholder="เช่น mhc_officer, psych_officer หรือ admin07"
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
              required
              placeholder="กรอกรหัสผ่าน"
              class="w-full pl-10 pr-3.5 py-2.5 bg-slate-50 border border-slate-300 rounded-xl text-sm focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 font-medium"
            />
          </div>
        </div>

        <button
          type="submit"
          :disabled="loading"
          class="w-full py-3 px-4 rounded-xl text-sm font-bold text-white bg-gradient-to-r from-blue-600 via-sky-500 to-cyan-500 hover:from-blue-700 hover:to-sky-600 active:scale-98 transition-all shadow-md shadow-blue-400/25 flex items-center justify-center gap-2 disabled:opacity-50"
        >
          <LogIn class="w-4 h-4" />
          <span>{{ loading ? 'กำลังเข้าสู่ระบบ...' : 'เข้าสู่ระบบ' }}</span>
        </button>
      </form>

      <!-- Divider -->
      <div class="relative my-6">
        <div class="absolute inset-0 flex items-center">
          <div class="w-full border-t border-slate-200"></div>
        </div>
        <div class="relative flex justify-center text-xs uppercase">
          <span class="bg-white px-3 text-slate-400 font-bold">หรือเลือกบัญชีทดสอบทั้ง 4 สิทธิ์</span>
        </div>
      </div>

      <!-- Test Accounts Quick Fill Cards -->
      <div class="space-y-3">
        <!-- Account 1: MHC Officer (Step 1) -->
        <div class="p-3.5 rounded-2xl border border-sky-200 bg-sky-50/60 hover:bg-sky-50 transition-all flex flex-col justify-between gap-2.5">
          <div class="flex items-start justify-between">
            <div class="flex items-center gap-2.5">
              <div class="w-8 h-8 rounded-lg bg-sky-600 text-white flex items-center justify-center font-bold text-xs shrink-0">
                1
              </div>
              <div>
                <div class="text-xs font-black text-sky-950">สิทธิ์ที่ 1: เจ้าหน้าที่ศูนย์สุขภาพจิตที่ 7</div>
                <div class="text-[11px] text-sky-700">บันทึกเหตุการณ์เบื้องต้น &amp; ส่งต่อ (Step 1)</div>
              </div>
            </div>
            <span class="text-[10px] font-bold px-2 py-0.5 rounded-full bg-sky-100 text-sky-800 border border-sky-200">
              Step 1
            </span>
          </div>

          <div class="bg-white/80 p-2 rounded-lg border border-sky-100 text-[11px] space-y-0.5 font-mono">
            <div><span class="text-slate-400 font-sans">Username:</span> <strong class="text-sky-900">mhc_officer</strong></div>
            <div><span class="text-slate-400 font-sans">Password:</span> <strong class="text-sky-900">password123</strong> <span class="text-slate-400 font-sans">(หรือ mhc123)</span></div>
          </div>

          <button
            type="button"
            @click="quickLogin('mhc_officer', 'password123')"
            :disabled="loading"
            class="w-full py-1.5 px-3 rounded-lg text-xs font-bold text-white bg-sky-600 hover:bg-sky-700 active:bg-sky-800 transition-colors flex items-center justify-center gap-1.5 shadow-xs"
          >
            <CheckCircle class="w-3.5 h-3.5" />
            <span>เข้าใช้งานสิทธิ์ศูนย์สุขภาพจิตที่ 7 ทันที</span>
          </button>
        </div>

        <!-- Account 2: Psychiatric Hospital Officer (Step 2) -->
        <div class="p-3.5 rounded-2xl border border-purple-200 bg-purple-50/60 hover:bg-purple-50 transition-all flex flex-col justify-between gap-2.5">
          <div class="flex items-start justify-between">
            <div class="flex items-center gap-2.5">
              <div class="w-8 h-8 rounded-lg bg-purple-600 text-white flex items-center justify-center font-bold text-xs shrink-0">
                2
              </div>
              <div>
                <div class="text-xs font-black text-purple-950">สิทธิ์ที่ 2: รพ.จิตเวชขอนแก่น (Final Approve)</div>
                <div class="text-[11px] text-purple-700">ทำได้ครบทุกข้อ 1–11 + สิทธิ์พิเศษกด Approve ก่อนส่งออก Word/PDF</div>
              </div>
            </div>
            <span class="text-[10px] font-bold px-2 py-0.5 rounded-full bg-purple-100 text-purple-800 border border-purple-200">
              Step 2
            </span>
          </div>

          <div class="bg-white/80 p-2 rounded-lg border border-purple-100 text-[11px] space-y-0.5 font-mono">
            <div><span class="text-slate-400 font-sans">Username:</span> <strong class="text-purple-900">psych_officer</strong></div>
            <div><span class="text-slate-400 font-sans">Password:</span> <strong class="text-purple-900">password123</strong> <span class="text-slate-400 font-sans">(หรือ psych123)</span></div>
          </div>

          <button
            type="button"
            @click="quickLogin('psych_officer', 'password123')"
            :disabled="loading"
            class="w-full py-1.5 px-3 rounded-lg text-xs font-bold text-white bg-purple-600 hover:bg-purple-700 active:bg-purple-800 transition-colors flex items-center justify-center gap-1.5 shadow-xs"
          >
            <CheckCircle class="w-3.5 h-3.5" />
            <span>เข้าใช้งานสิทธิ์ รพ.จิตเวชขอนแก่น ทันที</span>
          </button>
        </div>

        <!-- Account 3: Child Psychiatric Northeast (Step 2 for < 18) -->
        <div class="p-3.5 rounded-2xl border border-teal-200 bg-teal-50/60 hover:bg-teal-50 transition-all flex flex-col justify-between gap-2.5">
          <div class="flex items-start justify-between">
            <div class="flex items-center gap-2.5">
              <div class="w-8 h-8 rounded-lg bg-teal-600 text-white flex items-center justify-center font-bold text-xs shrink-0">
                3
              </div>
              <div>
                <div class="text-xs font-black text-teal-950">สิทธิ์ที่ 3: เจ้าหน้าที่ ส.เด็กอีสาน</div>
                <div class="text-[11px] text-teal-700">นำเข้า Excel (Append), คีย์และแก้ไขได้ครบทุกข้อ 1–11</div>
              </div>
            </div>
            <span class="text-[10px] font-bold px-2 py-0.5 rounded-full bg-teal-100 text-teal-800 border border-teal-200">
              Step 2
            </span>
          </div>

          <div class="bg-white/80 p-2 rounded-lg border border-teal-100 text-[11px] space-y-0.5 font-mono">
            <div><span class="text-slate-400 font-sans">Username:</span> <strong class="text-teal-900">child_psych_officer</strong></div>
            <div><span class="text-slate-400 font-sans">Password:</span> <strong class="text-teal-900">password123</strong> <span class="text-slate-400 font-sans">(หรือ child123)</span></div>
          </div>

          <button
            type="button"
            @click="quickLogin('child_psych_officer', 'password123')"
            :disabled="loading"
            class="w-full py-1.5 px-3 rounded-lg text-xs font-bold text-white bg-teal-600 hover:bg-teal-700 active:bg-teal-800 transition-colors flex items-center justify-center gap-1.5 shadow-xs"
          >
            <CheckCircle class="w-3.5 h-3.5" />
            <span>เข้าใช้งานสิทธิ์ ส.เด็กอีสาน ทันที</span>
          </button>
        </div>

        <!-- Account 4: System Admin 07 -->
        <div class="p-3.5 rounded-2xl border border-blue-800 bg-gradient-to-br from-blue-950 to-slate-900 text-white transition-all flex flex-col justify-between gap-2.5">
          <div class="flex items-start justify-between">
            <div class="flex items-center gap-2.5">
              <div class="w-8 h-8 rounded-lg bg-sky-400 text-blue-950 flex items-center justify-center font-black text-xs shrink-0">
                07
              </div>
              <div>
                <div class="text-xs font-black text-white">สิทธิ์ที่ 4: ผู้ดูแลระบบ (Admin 07)</div>
                <div class="text-[11px] text-sky-200">จัดการได้ทุกอย่าง (1–11, Excel Replace, ลบได้ทุกเคส) &bull; Approve เฉพาะ รพจ.</div>
              </div>
            </div>
            <span class="text-[10px] font-bold px-2 py-0.5 rounded-full bg-sky-400/20 text-sky-200 border border-sky-400/40">
              Admin 07
            </span>
          </div>

          <div class="bg-blue-900/60 p-2 rounded-lg border border-blue-700/70 text-[11px] space-y-0.5 font-mono">
            <div><span class="text-sky-200/80 font-sans">Username:</span> <strong class="text-sky-300">admin07</strong></div>
            <div><span class="text-sky-200/80 font-sans">Password:</span> <strong class="text-sky-300">password123</strong> <span class="text-sky-200/70 font-sans">(หรือ admin07)</span></div>
          </div>

          <button
            type="button"
            @click="quickLogin('admin07', 'password123')"
            :disabled="loading"
            class="w-full py-1.5 px-3 rounded-lg text-xs font-bold text-blue-950 bg-sky-300 hover:bg-sky-200 transition-colors flex items-center justify-center gap-1.5 shadow-xs"
          >
            <CheckCircle class="w-3.5 h-3.5" />
            <span>เข้าใช้งานสิทธิ์ Admin 07 ทันที</span>
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { useRoute } from 'vue-router'
import { ShieldAlert, User, Lock, LogIn, AlertCircle, CheckCircle } from 'lucide-vue-next'
import { useAuth } from '~/composables/useAuth'

const route = useRoute()
const { isLoggedIn, currentUser, loginWithCredentials, logout } = useAuth()

const username = ref('mhc_officer')
const password = ref('password123')
const loading = ref(false)
const errorMessage = ref('')

const redirectPath = computed(() => {
  return route.query.redirect || '/'
})

const redirectReason = computed(() => {
  return !!route.query.redirect
})

const handleLogin = async () => {
  errorMessage.value = ''
  loading.value = true
  try {
    const success = await loginWithCredentials(username.value, password.value)
    if (success) {
      await navigateTo(redirectPath.value)
    }
  } catch (err) {
    errorMessage.value = err.data?.detail || 'ชื่อผู้ใช้งานหรือรหัสผ่านไม่ถูกต้อง'
  } finally {
    loading.value = false
  }
}

const quickLogin = async (u, p) => {
  username.value = u
  password.value = p
  await handleLogin()
}
</script>
