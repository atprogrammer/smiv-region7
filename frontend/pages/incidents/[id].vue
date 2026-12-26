<template>
  <div class="space-y-6">
    <!-- Header -->
    <div class="bg-white p-5 rounded-2xl border border-slate-200 shadow-sm flex flex-col sm:flex-row sm:items-center justify-between gap-4">
      <div>
        <div class="flex items-center gap-2 text-xs font-semibold text-sky-600 mb-1">
          <NuxtLink to="/incidents" class="hover:underline flex items-center gap-1">
            <ArrowLeft class="w-3.5 h-3.5" />
            <span>กลับไปหน้ารายการ</span>
          </NuxtLink>
          <span>&bull;</span>
          <span
            v-if="incident"
            class="px-2.5 py-0.5 rounded-full font-bold text-xs"
            :class="incident.verification_status === 'verified'
              ? 'bg-emerald-100 text-emerald-800 border border-emerald-300'
              : 'bg-amber-100 text-amber-800 border border-amber-300'"
          >
            {{ incident.verification_status === 'verified'
              ? '🟢 รับรองผลทางจิตเวชแล้ว'
              : (incident.perpetrator_age !== null && incident.perpetrator_age !== undefined && incident.perpetrator_age < 18
                ? '🟡 รอ ส.เด็กอีสานตรวจสอบ (<18 ปี)'
                : '🟡 รอ รพ.จิตเวชขอนแก่นตรวจสอบ (Step 2)') }}
          </span>
          <span
            v-if="incident"
            class="px-2.5 py-0.5 rounded-full font-bold text-xs"
            :class="incident.sat_approval_status === 'approved'
              ? 'bg-sky-100 text-sky-800 border border-sky-300'
              : 'bg-orange-100 text-orange-800 border border-orange-300'"
          >
            {{ incident.sat_approval_status === 'approved'
              ? '✓ หน.ทีม SAT Approve แล้ว'
              : '🔒 รอ หน.ทีม SAT Approve' }}
          </span>
          <span
            v-if="incident && incident.perpetrator_age !== null && incident.perpetrator_age !== undefined && incident.perpetrator_age < 18"
            class="px-2 py-0.5 rounded-full font-bold text-xs bg-teal-100 text-teal-800 border border-teal-200"
          >
            อายุ {{ incident.perpetrator_age }} ปี (ส.เด็กอีสาน)
          </span>
        </div>
        <h1 class="text-xl sm:text-2xl font-extrabold text-slate-900 tracking-tight">
          {{ incident ? incident.title : 'รายละเอียดเหตุการณ์' }}
        </h1>
        <p class="text-sm text-slate-500 mt-0.5">
          รหัสเหตุการณ์ #{{ incidentId }} &bull; จังหวัด {{ incident?.province }} &bull; เขตสุขภาพ {{ incident?.health_region }}
        </p>
      </div>

      <!-- Export & Delete Buttons -->
      <div v-if="incident" class="flex flex-wrap items-center gap-2">
        <template v-if="incident.sat_approval_status === 'approved'">
          <button
            type="button"
            @click="handleExport('docx')"
            class="px-3.5 py-2 rounded-xl bg-blue-50 border border-blue-200 hover:bg-blue-100 text-xs font-semibold text-blue-700 flex items-center gap-1.5 transition-colors shadow-sm"
            title="ดาวน์โหลด Word เพื่อนำส่งส่วนกลาง (PM กบบส.)"
          >
            <FileText class="w-4 h-4 text-blue-600" />
            <span>ดาวน์โหลด Word (.docx)</span>
          </button>
          <button
            type="button"
            @click="handleExport('pdf')"
            class="px-3.5 py-2 rounded-xl bg-red-50 border border-red-200 hover:bg-red-100 text-xs font-semibold text-red-700 flex items-center gap-1.5 transition-colors shadow-sm"
            title="ดาวน์โหลด PDF เพื่อนำส่งส่วนกลาง (PM กบบส.)"
          >
            <FileDown class="w-4 h-4 text-red-600" />
            <span>ดาวน์โหลด PDF</span>
          </button>
        </template>
        <template v-else>
          <span
            class="px-3.5 py-2 rounded-xl bg-slate-100 border border-slate-200 text-xs font-semibold text-slate-400 flex items-center gap-1.5 cursor-not-allowed"
            title="ต้องรอ หน.ทีม SAT (รพจ.ขอนแก่น) กด Approve รายงานก่อนจึงจะดาวน์โหลดส่งส่วนกลาง (PM กบบส.) ได้"
          >
            <Lock class="w-3.5 h-3.5" />
            <span>Word/PDF (รอ SAT Approve)</span>
          </span>
        </template>
        <!-- Delete is allowed ONLY for owner or Admin 07 -->
        <button
          v-if="canDeleteIncident(incident)"
          type="button"
          @click="isDeleteModalOpen = true"
          class="px-3 py-2 rounded-xl border border-rose-200 bg-rose-50 hover:bg-rose-100 text-xs font-semibold text-rose-700 flex items-center gap-1.5 transition-colors shadow-sm"
        >
          <Trash2 class="w-4 h-4 text-rose-600" />
          <span>ลบเหตุการณ์</span>
        </button>
      </div>
    </div>

    <!-- Step 3: SAT Approval Control Panel (PM กบบส. / กรมสุขภาพจิต Export Gate) -->
    <div
      v-if="incident"
      class="p-4 rounded-2xl border shadow-xs flex flex-col lg:flex-row lg:items-center justify-between gap-4"
      :class="incident.sat_approval_status === 'approved'
        ? 'bg-gradient-to-r from-sky-50 via-blue-50/70 to-white border-sky-200 text-blue-950'
        : 'bg-gradient-to-r from-amber-50 via-orange-50/70 to-white border-amber-200 text-amber-950'"
    >
      <div class="flex items-start gap-3">
        <div
          class="w-10 h-10 rounded-xl flex items-center justify-center shrink-0 shadow-xs"
          :class="incident.sat_approval_status === 'approved' ? 'bg-blue-600 text-white' : 'bg-amber-500 text-white'"
        >
          <BadgeCheck v-if="incident.sat_approval_status === 'approved'" class="w-5 h-5" />
          <Lock v-else class="w-5 h-5" />
        </div>
        <div class="text-xs sm:text-sm">
          <div class="font-extrabold">
            {{ incident.sat_approval_status === 'approved'
              ? 'ผ่านการตรวจสอบความถูกต้องครบถ้วนครั้งสุดท้ายแล้ว (โดย รพจ.ขอนแก่น) — พร้อมส่งออก Word/PDF'
              : 'รอการตรวจสอบความถูกต้องครบถ้วนครั้งสุดท้าย (Final Approve) จาก รพ.จิตเวชขอนแก่นฯ เท่านั้น' }}
          </div>
          <div v-if="incident.sat_approval_status === 'approved'" class="text-xs text-slate-600 mt-0.5">
            ผู้อนุมัติ: <strong>{{ incident.sat_approved_by_name || 'รพ.จิตเวชขอนแก่นราชนครินทร์' }}</strong>
            <span v-if="incident.sat_approved_by_position"> ({{ incident.sat_approved_by_position }})</span>
            <span v-if="incident.sat_approved_at"> &bull; {{ formatApprovalDate(incident.sat_approved_at) }}</span>
            <div v-if="incident.sat_approval_notes" class="text-slate-500 mt-0.5">หมายเหตุ: {{ incident.sat_approval_notes }}</div>
          </div>
          <div v-else class="text-xs text-amber-800/90 mt-0.5">
            ปุ่มดาวน์โหลด Word และ PDF จะปลดล็อกเมื่อ <strong>รพ.จิตเวชขอนแก่นราชนครินทร์</strong> กดยืนยัน Approve ครั้งสุดท้ายแล้วเท่านั้น
          </div>
        </div>
      </div>

      <div v-if="canApproveSAT" class="flex flex-col sm:flex-row items-stretch sm:items-center gap-2 shrink-0">
        <input
          v-if="incident.sat_approval_status !== 'approved'"
          v-model="satNotes"
          type="text"
          placeholder="หมายเหตุการตรวจสอบ (ถ้ามี)"
          class="px-3 py-2 text-xs bg-white border border-blue-200 rounded-xl focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
        />
        <button
          v-if="incident.sat_approval_status !== 'approved'"
          type="button"
          :disabled="isApprovingSAT"
          @click="handleSatApprove('approved')"
          class="px-4 py-2 rounded-xl bg-gradient-to-r from-blue-600 to-sky-500 hover:from-blue-700 hover:to-sky-600 text-white text-xs font-bold flex items-center justify-center gap-1.5 shadow-sm transition-all disabled:opacity-50"
        >
          <BadgeCheck class="w-4 h-4" />
          <span>{{ isApprovingSAT ? 'กำลังบันทึก...' : 'Approve ความถูกต้องครั้งสุดท้าย (รพจ.ขอนแก่น)' }}</span>
        </button>
        <button
          v-else
          type="button"
          :disabled="isApprovingSAT"
          @click="handleSatApprove('pending')"
          class="px-3 py-1.5 rounded-xl bg-white border border-slate-200 hover:bg-rose-50 hover:text-rose-700 hover:border-rose-200 text-slate-600 text-xs font-semibold transition-colors disabled:opacity-50"
        >
          ยกเลิกการ Approve
        </button>
      </div>
    </div>

    <!-- Guest Mode Banner -->
    <div
      v-if="!isLoggedIn"
      class="p-4 rounded-2xl bg-amber-50 border border-amber-200 text-amber-900 flex flex-col sm:flex-row items-start sm:items-center justify-between gap-3 shadow-xs"
    >
      <div class="flex items-center gap-2.5">
        <Lock class="w-5 h-5 text-amber-600 shrink-0" />
        <div class="text-xs sm:text-sm font-semibold">
          <strong class="font-bold">โหมดผู้เยี่ยมชม (อ่านอย่างเดียว):</strong> ข้อมูลในหน้านี้ไม่สามารถแก้ไขหรือลบได้ หากต้องการแก้ไขหรือรับรองผลประวัติจิตเวช กรุณาเข้าสู่ระบบ
        </div>
      </div>
      <NuxtLink
        :to="`/login?redirect=/incidents/${incidentId}`"
        class="px-4 py-2 rounded-xl bg-amber-600 hover:bg-amber-700 text-white text-xs font-bold shrink-0 transition-colors flex items-center gap-1.5 shadow-xs"
      >
        <LogIn class="w-3.5 h-3.5" />
        <span>เข้าสู่ระบบเพื่อแก้ไข</span>
      </NuxtLink>
    </div>

    <!-- Loading State -->
    <div v-if="loading" class="py-16 text-center text-slate-400">
      <div class="animate-spin w-8 h-8 border-4 border-sky-600 border-t-transparent rounded-full mx-auto mb-3"></div>
      <p class="text-sm">กำลังโหลดข้อมูลเหตุการณ์...</p>
    </div>

    <!-- Incident Form / A4 Preview Component -->
    <IncidentForm
      v-else-if="incident"
      :initialData="incident"
      :incidentId="incidentId"
      :isReadOnly="!isLoggedIn"
      :isSubmitting="isSubmitting"
      @submit="handleUpdate"
      @verified="handleVerified"
      @cancel="navigateTo('/incidents')"
    />

    <!-- Delete Confirmation Modal -->
    <ConfirmDeleteModal
      :isOpen="isDeleteModalOpen"
      :itemId="incidentId"
      :itemTitle="incident?.title"
      :isDeleting="isDeleting"
      @confirm="handleDelete"
      @cancel="isDeleteModalOpen = false"
    />
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { ArrowLeft, FileText, FileDown, Trash2, Lock, LogIn, BadgeCheck } from 'lucide-vue-next'
import IncidentForm from '~/components/IncidentForm.vue'
import ConfirmDeleteModal from '~/components/ConfirmDeleteModal.vue'
import { useApi } from '~/composables/useApi'
import { useAuth } from '~/composables/useAuth'

const { downloadAuthorizedFile } = useApi()
const { isLoggedIn, isStep2Verifier, canApproveSAT, canDeleteIncident, token, currentUser } = useAuth()

const handleExport = async (fmt) => {
  try {
    await downloadAuthorizedFile(`/api/incidents/${incidentId}/export/${fmt}`, `SMIV_${incidentId}.${fmt}`, token.value)
  } catch (e) {
    alert(e.message || 'ดาวน์โหลดไม่สำเร็จ')
  }
}

const route = useRoute()
const incidentId = route.params.id

const incident = ref(null)
const loading = ref(true)
const isSubmitting = ref(false)
const isDeleting = ref(false)
const isDeleteModalOpen = ref(false)
const isApprovingSAT = ref(false)
const satNotes = ref('')

const formatApprovalDate = (val) => {
  if (!val) return ''
  try {
    return new Date(val).toLocaleString('th-TH', { dateStyle: 'medium', timeStyle: 'short' })
  } catch {
    return val
  }
}

const handleSatApprove = async (statusVal) => {
  if (!canApproveSAT.value) return
  if (statusVal === 'pending' && !confirm('ต้องการยกเลิกสถานะ Approve ของรายงานนี้ใช่หรือไม่? (จะล็อกการดาวน์โหลด Word/PDF)')) return
  isApprovingSAT.value = true
  try {
    const res = await $fetch(`/api/incidents/${incidentId}/sat-approve`, {
      method: 'PUT',
      headers: token.value ? { Authorization: `Bearer ${token.value}` } : {},
      body: {
        sat_approval_status: statusVal,
        sat_approved_by_name: currentUser.value.name,
        sat_approved_by_position: currentUser.value.position || 'หน.ทีม SAT รพ.จิตเวชขอนแก่นราชนครินทร์',
        sat_approval_notes: satNotes.value || ''
      }
    })
    incident.value = res
    satNotes.value = ''
    alert(statusVal === 'approved' ? 'Approve รายงานเรียบร้อยแล้ว! สามารถดาวน์โหลดไฟล์ Word/PDF ส่งส่วนกลางได้ทันที' : 'ยกเลิกการ Approve เรียบร้อยแล้ว')
  } catch (e) {
    alert('เกิดข้อผิดพลาด: ' + (e.data?.detail || e.message))
  } finally {
    isApprovingSAT.value = false
  }
}

const handleVerified = (updated) => {
  if (updated) {
    incident.value = { ...incident.value, ...updated }
  } else {
    fetchIncident()
  }
}

const fetchIncident = async () => {
  if (!isLoggedIn.value) {
    loading.value = false
    navigateTo(`/login?redirect=/incidents/${incidentId}`)
    return
  }
  loading.value = true
  try {
    const res = await $fetch(`/api/incidents/${incidentId}`, {
      headers: token.value ? { Authorization: `Bearer ${token.value}` } : {}
    })
    incident.value = res
  } catch (e) {
    alert('ไม่พบข้อมูลเหตุการณ์นี้: ' + e.message)
    navigateTo('/incidents')
  } finally {
    loading.value = false
  }
}

const handleUpdate = async (payload) => {
  if (!isLoggedIn.value) {
    alert('กรุณาเข้าสู่ระบบก่อนแก้ไขข้อมูล')
    navigateTo(`/login?redirect=/incidents/${incidentId}`)
    return
  }
  isSubmitting.value = true
  try {
    await $fetch(`/api/incidents/${incidentId}`, {
      method: 'PUT',
      headers: token.value ? { Authorization: `Bearer ${token.value}` } : {},
      body: payload
    })
    alert('อัปเดตข้อมูลเหตุการณ์ครบทุกข้อ (1–11) เรียบร้อยแล้ว!')
    await fetchIncident()
  } catch (e) {
    alert('เกิดข้อผิดพลาดในการบันทึก: ' + (e.data?.detail || e.message))
  } finally {
    isSubmitting.value = false
  }
}

const handleDelete = async () => {
  if (!isLoggedIn.value) {
    alert('กรุณาเข้าสู่ระบบก่อนลบข้อมูล')
    navigateTo(`/login?redirect=/incidents/${incidentId}`)
    return
  }
  isDeleting.value = true
  try {
    await $fetch(`/api/incidents/${incidentId}`, {
      method: 'DELETE',
      headers: token.value ? { Authorization: `Bearer ${token.value}` } : {}
    })
    isDeleteModalOpen.value = false
    alert(`ลบเหตุการณ์ #${incidentId} เรียบร้อยแล้ว`)
    navigateTo('/incidents')
  } catch (e) {
    alert('เกิดข้อผิดพลาดในการลบ: ' + (e.data?.detail || e.message))
  } finally {
    isDeleting.value = false
  }
}

onMounted(() => {
  fetchIncident()
})
</script>
