<template>
  <div class="space-y-6">
    <!-- Header -->
    <div class="bg-white p-5 rounded-2xl border border-slate-200 shadow-sm flex items-center justify-between">
      <div>
        <div class="flex items-center gap-2 text-xs font-semibold text-sky-600 mb-1">
          <NuxtLink to="/incidents" class="hover:underline flex items-center gap-1">
            <ArrowLeft class="w-3.5 h-3.5" />
            <span>กลับไปหน้ารายการ</span>
          </NuxtLink>
        </div>
        <h1 class="text-xl sm:text-2xl font-extrabold text-slate-900 tracking-tight">
          บันทึกข้อมูลแบบฟอร์มรายงานเหตุการณ์ความรุนแรงในสังคม และผลกระทบ
        </h1>
        <p class="text-sm text-slate-500 mt-0.5">
          กรอกรายละเอียดตามแบบฟอร์มราชการฉบับปรับปรุงใหม่ (11 ข้อหลัก ตรงตามแบบฟอร์มหลังประชุม 100%)
        </p>
      </div>
    </div>

    <!-- Case 1: NOT LOGGED IN (GUEST) -->
    <div
      v-if="!isLoggedIn"
      class="bg-white p-8 sm:p-12 rounded-3xl border border-amber-200 shadow-lg text-center max-w-xl mx-auto space-y-5"
    >
      <div class="w-16 h-16 rounded-2xl bg-amber-100 text-amber-600 flex items-center justify-center mx-auto shadow-xs">
        <Lock class="w-8 h-8" />
      </div>
      <div class="space-y-2">
        <h2 class="text-xl sm:text-2xl font-black text-slate-900">
          จำเป็นต้องเข้าสู่ระบบก่อนบันทึกข้อมูล
        </h2>
        <p class="text-sm text-slate-600 leading-relaxed max-w-md mx-auto">
          การเพิ่ม ลบ หรือแก้ไขข้อมูลเหตุการณ์ ต้องผ่านการเข้าสู่ระบบเพื่อยืนยันตัวตนเจ้าหน้าที่ก่อนเท่านั้น (เฉพาะเจ้าหน้าที่ศูนย์สุขภาพจิตที่ 7 Step 1)
        </p>
      </div>

      <div class="pt-3 flex flex-col sm:flex-row items-center justify-center gap-3">
        <NuxtLink
          to="/login?redirect=/incidents/new"
          class="w-full sm:w-auto px-6 py-2.5 rounded-xl font-bold text-sm text-white bg-gradient-to-r from-sky-600 to-indigo-600 hover:from-sky-700 hover:to-indigo-700 shadow-md shadow-indigo-500/20 active:scale-98 transition-all flex items-center justify-center gap-2"
        >
          <LogIn class="w-4 h-4" />
          <span>เข้าสู่ระบบตอนนี้</span>
        </NuxtLink>
        <NuxtLink
          to="/incidents"
          class="w-full sm:w-auto px-5 py-2.5 rounded-xl font-semibold text-sm border border-slate-300 text-slate-700 hover:bg-slate-50 transition-colors"
        >
          กลับไปหน้ารายการ
        </NuxtLink>
      </div>
    </div>

    <!-- Case 2: LOGGED IN AS STEP 2 VERIFIER (Cannot Create) -->
    <div
      v-else-if="isStep2Verifier"
      class="p-6 rounded-2xl bg-amber-50 border-2 border-amber-200 text-amber-950 shadow-sm space-y-4"
    >
      <div class="flex items-start gap-3">
        <AlertTriangle class="w-6 h-6 text-amber-600 shrink-0 mt-0.5" />
        <div class="space-y-2">
          <h4 class="font-bold text-base text-amber-900">
            ท่านกำลังใช้งานในสิทธิ์ "{{ currentUser.name }} (Step 2)"
          </h4>
          <p class="text-sm text-amber-800 leading-relaxed">
            สิทธิ์ผู้ตรวจสอบ Step 2 มีหน้าที่ตรวจสอบประวัติข้อ 4 ของเหตุการณ์ที่ศูนย์สุขภาพจิตที่ 7 ได้บันทึกรายงานเข้ามาแล้ว การสร้างรายงานเหตุการณ์ใหม่ (Step 1) เป็นหน้าที่ของเจ้าหน้าที่ศูนย์สุขภาพจิตที่ 7
          </p>
          <div class="pt-2 flex flex-wrap gap-2.5">
            <NuxtLink
              to="/incidents"
              class="px-4 py-2 rounded-xl bg-amber-600 hover:bg-amber-700 text-white text-xs font-bold transition-colors"
            >
              ไปที่หน้ารายการเพื่อเลือกเหตุการณ์ที่รอการตรวจสอบ
            </NuxtLink>
          </div>
        </div>
      </div>
    </div>

    <!-- Case 3: LOGGED IN AS MHC (Allowed to create) -->
    <IncidentForm
      v-else
      :isSubmitting="isSubmitting"
      @submit="handleCreate"
      @cancel="navigateTo('/incidents')"
    />
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { ArrowLeft, AlertTriangle, Lock, LogIn } from 'lucide-vue-next'
import IncidentForm from '~/components/IncidentForm.vue'
import { useAuth } from '~/composables/useAuth'

const { isLoggedIn, isStep2Verifier, currentUser } = useAuth()
const isSubmitting = ref(false)

const handleCreate = async (payload) => {
  if (!isLoggedIn.value) {
    alert('กรุณาเข้าสู่ระบบก่อนบันทึกข้อมูล')
    navigateTo('/login?redirect=/incidents/new')
    return
  }
  isSubmitting.value = true
  try {
    const created = await $fetch('/api/incidents', {
      method: 'POST',
      body: payload
    })
    alert('บันทึกข้อมูลเรียบร้อยแล้ว!')
    navigateTo(`/incidents/${created.id}`)
  } catch (e) {
    alert('เกิดข้อผิดพลาดในการบันทึกข้อมูล: ' + (e.data?.detail || e.message))
  } finally {
    isSubmitting.value = false
  }
}
</script>
