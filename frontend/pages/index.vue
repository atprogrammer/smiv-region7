<template>
  <div class="space-y-6">
    <!-- Executive Dashboard Hero Header (Aurora Mesh) -->
    <div class="relative overflow-hidden hero-aurora text-white p-6 sm:p-7 rounded-3xl border border-white/25 shadow-[0_20px_50px_-15px_rgba(37,99,235,0.38)]">
      <!-- Decorative luminous orbs -->
      <div class="absolute -right-16 -top-16 w-72 h-72 bg-cyan-300/25 rounded-full blur-3xl pointer-events-none"></div>
      <div class="absolute left-1/3 -bottom-20 w-64 h-64 bg-indigo-300/25 rounded-full blur-3xl pointer-events-none"></div>

      <div class="relative z-10 flex flex-col lg:flex-row lg:items-center justify-between gap-5">
        <div>
          <!-- Context pill -->
          <div class="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-white/20 backdrop-blur-sm border border-white/30 text-xs font-bold text-white mb-2.5">
            <Shield class="w-3.5 h-3.5 text-sky-100" />
            <span>กระทรวงสาธารณสุข &bull; เขตสุขภาพที่ 7 (ร้อยแก่นสารสินธุ์)</span>
          </div>

          <h1 class="text-2xl sm:text-3xl font-black text-white tracking-tight flex items-center gap-2.5 drop-shadow-xs">
            <span>แดชบอร์ดภาพรวมสถานการณ์ความรุนแรงในสังคม</span>
          </h1>
          <p class="text-sm text-sky-50/95 mt-1 max-w-2xl leading-relaxed">
            ระบบ SMIV (Serious Mental Illness with High Risk to Violence) ติดตามประวัติจิตเวช สารเสพติด ปัจจัยกระตุ้น 5 สัญญาณเตือน และการช่วยเหลือ
          </p>
        </div>

        <!-- Filters & Action Bar -->
        <div class="flex flex-wrap items-center gap-2.5">
          <!-- Fiscal Year Filter -->
          <div class="flex items-center gap-2 bg-white/95 hover:bg-white transition-colors border border-white/60 rounded-xl px-3 py-2 text-xs shadow-sm">
            <Calendar class="w-4 h-4 text-blue-600" />
            <div class="flex flex-col">
              <span class="text-[10px] font-bold text-blue-500 uppercase leading-none">ปีงบประมาณ</span>
              <select
                v-model="selectedYear"
                @change="fetchDashboard"
                class="bg-transparent text-sm font-extrabold text-blue-950 focus:outline-none cursor-pointer pr-2 mt-0.5"
              >
                <option v-for="yr in availableYears" :key="yr" :value="yr">
                  {{ yr }} {{ yr === currentThaiYear ? '(ปัจจุบัน)' : '' }}
                </option>
              </select>
            </div>
          </div>

          <!-- Province Filter -->
          <div class="flex items-center gap-2 bg-white/95 hover:bg-white transition-colors border border-white/60 rounded-xl px-3 py-2 text-xs shadow-sm">
            <MapPin class="w-4 h-4 text-sky-600" />
            <div class="flex flex-col">
              <span class="text-[10px] font-bold text-sky-500 uppercase leading-none">พื้นที่</span>
              <select
                v-model="selectedProvince"
                @change="fetchDashboard"
                class="bg-transparent text-sm font-extrabold text-blue-950 focus:outline-none cursor-pointer pr-2 mt-0.5"
              >
                <option value="">ทุกจังหวัด (เขตสุขภาพที่ 7)</option>
                <option v-for="prov in availableProvinces" :key="prov" :value="prov">
                  จังหวัด{{ prov }}
                </option>
              </select>
            </div>
          </div>

          <!-- New Incident Button (All logged-in roles) -->
          <NuxtLink
            v-if="isLoggedIn"
            to="/incidents/new"
            class="px-4 py-2.5 bg-white hover:bg-blue-50 active:scale-98 text-blue-700 rounded-xl text-sm font-extrabold shadow-md shadow-blue-900/15 flex items-center gap-2 transition-all"
          >
            <Plus class="w-4 h-4 text-blue-600" />
            <span>บันทึกเหตุการณ์ใหม่</span>
          </NuxtLink>
          <NuxtLink
            v-else-if="!isLoggedIn"
            to="/login?redirect=/incidents/new"
            class="px-4 py-2 bg-white/95 hover:bg-white border border-white/60 text-blue-700 rounded-xl text-xs sm:text-sm font-bold shadow-sm flex items-center gap-2 transition-all"
            title="เข้าสู่ระบบเพื่อบันทึกเหตุการณ์ใหม่"
          >
            <Lock class="w-4 h-4 text-blue-600" />
            <span>เข้าสู่ระบบเพื่อบันทึกใหม่</span>
          </NuxtLink>
        </div>
      </div>
    </div>

    <!-- Toast Notification -->
    <div
      v-if="toastMessage"
      class="p-4 rounded-2xl bg-emerald-50 border border-emerald-200 text-emerald-900 text-sm font-semibold flex items-center justify-between shadow-sm animate-in fade-in"
    >
      <div class="flex items-center gap-2.5">
        <CheckCircle class="w-5 h-5 text-emerald-600" />
        <span>{{ toastMessage }}</span>
      </div>
      <button @click="toastMessage = ''" class="text-emerald-700 hover:text-emerald-900 text-xs font-bold px-2 py-1 rounded-md bg-emerald-100/60">
        ปิด
      </button>
    </div>

    <!-- Loading State -->
    <div v-if="pending" class="py-24 text-center text-slate-400">
      <div class="animate-spin w-10 h-10 border-4 border-indigo-600 border-t-transparent rounded-full mx-auto mb-3"></div>
      <p class="text-sm font-semibold text-slate-600">กำลังประมวลผลข้อมูลแดชบอร์ด เขตสุขภาพที่ 7...</p>
    </div>

    <!-- Dashboard Content -->
    <template v-else-if="summary">
      <!-- 1. KPI Statistic Cards -->
      <DashboardStatCards :summary="summary" />

      <!-- 2. Fiscal Monthly Trend Chart (Line / Bar + Multi-Year Compare) -->
      <DashboardTrendChart
        :trendData="summary.monthly_trend"
        :multiYearData="summary.multi_year_trend"
        :fiscalYear="summary.fiscal_year"
      />

      <!-- 3. Interactive Spatial GIS Map (Health Region 7 - 4 Provinces) -->
      <DashboardRegionMap
        :provinceData="summary.province_breakdown"
        :selectedProvince="selectedProvince"
        @select-province="handleMapSelectProvince"
      />

      <!-- 4. Advanced Statistical Analytics: Province Distribution & Time Slots -->
      <DashboardAnalytics
        :provinceData="summary.province_breakdown"
        :timeSlotData="summary.time_slot_breakdown"
        :totalIncidents="summary.total_incidents"
      />

      <!-- 5. Clinical & Operational Insights (เพศ/อายุ + ข้อ 4, 5, 6, 10, 11) -->
      <DashboardClinicalInsights
        :genderData="summary.gender_breakdown"
        :ageGroupData="summary.age_group_breakdown"
        :perpHistory="summary.perp_history_breakdown"
        :triggerFactors="summary.trigger_factors_breakdown"
        :warningSigns="summary.warning_signs_breakdown"
        :affectedAssists="summary.affected_assists_breakdown"
        :coordinatingAgencies="summary.coordinating_agencies_breakdown"
      />

      <!-- 6. Impact Group Breakdown Section (4 กลุ่ม — Aurora Glass Cards) -->
      <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <div
          v-for="group in summary.impact_breakdown"
          :key="group.group_name"
          class="glass-card p-5 flex flex-col justify-between hover:-translate-y-0.5 hover:shadow-xl relative overflow-hidden"
        >
          <!-- Soft corner aurora glow -->
          <div
            class="absolute -right-8 -top-8 w-24 h-24 rounded-full blur-2xl pointer-events-none opacity-60"
            :class="group.group_name === 'ประชาชน'
              ? 'bg-rose-400/35'
              : (group.group_name === 'บุคลากรกรมสุขภาพจิต'
                ? 'bg-teal-400/35'
                : (group.group_name === 'เจ้าหน้าที่หน่วยงานอื่น'
                  ? 'bg-sky-400/35'
                  : 'bg-indigo-400/35'))"
          ></div>

          <div class="relative z-10 flex items-center justify-between pb-3 border-b border-slate-100/80 gap-2">
            <div class="flex items-center gap-2.5">
              <div
                class="w-9 h-9 rounded-xl flex items-center justify-center font-bold text-xs shrink-0 text-white shadow-lg"
                :class="group.group_name === 'ประชาชน'
                  ? 'bg-gradient-to-tr from-rose-500 to-pink-500 shadow-rose-500/25'
                  : (group.group_name === 'บุคลากรกรมสุขภาพจิต'
                    ? 'bg-gradient-to-tr from-emerald-500 to-teal-400 shadow-teal-500/25'
                    : (group.group_name === 'เจ้าหน้าที่หน่วยงานอื่น'
                      ? 'bg-gradient-to-tr from-sky-500 to-blue-600 shadow-sky-500/25'
                      : 'bg-gradient-to-tr from-violet-500 to-indigo-600 shadow-indigo-500/25'))"
              >
                <Stethoscope v-if="group.group_name === 'บุคลากรกรมสุขภาพจิต'" class="w-4 h-4" />
                <Shield v-else-if="group.group_name === 'เจ้าหน้าที่หน่วยงานอื่น'" class="w-4 h-4" />
                <Users v-else-if="group.group_name === 'ประชาชน'" class="w-4 h-4" />
                <AlertTriangle v-else class="w-4 h-4" />
              </div>
              <h4 class="font-extrabold text-slate-900 text-xs sm:text-sm leading-tight">{{ group.group_name }}</h4>
            </div>
          </div>

          <div class="relative z-10 grid grid-cols-2 gap-2.5 mt-3.5">
            <div class="bg-rose-50/75 p-3 rounded-2xl text-center border border-rose-100/90">
              <span class="block text-[11px] text-rose-700 font-bold">เสียชีวิต</span>
              <span class="text-2xl font-black text-rose-600">{{ group.deaths_total }}</span>
            </div>
            <div class="bg-amber-50/75 p-3 rounded-2xl text-center border border-amber-100/90">
              <span class="block text-[11px] text-amber-700 font-bold">บาดเจ็บ</span>
              <span class="text-2xl font-black text-amber-600">{{ group.injured_total }}</span>
            </div>
          </div>

          <div class="relative z-10 mt-3 pt-2.5 border-t border-slate-100/80 flex items-center justify-between text-[11px] text-slate-600">
            <span>Admit: <strong class="text-rose-600">{{ group.admit || 0 }}</strong></span>
            <span>Refer: <strong class="text-blue-600">{{ group.refer || 0 }}</strong></span>
            <span>D/C: <strong class="text-teal-600">{{ group.dc || 0 }}</strong></span>
          </div>
        </div>
      </div>

      <!-- 6. Recent Incidents Table with Edit & Delete actions -->
      <div class="glass-card overflow-hidden">
        <div class="p-6 border-b border-blue-100/70 bg-gradient-to-r from-blue-50/70 via-white/60 to-cyan-50/50 flex flex-col sm:flex-row sm:items-center justify-between gap-3">
          <div>
            <h3 class="font-black text-blue-950 text-lg">เหตุการณ์ล่าสุด (Recent Incidents)</h3>
            <p class="text-xs text-slate-500 mt-0.5">สามารถตรวจสอบ แก้ไข ลบข้อมูล หรือดาวน์โหลดแบบฟอร์ม Word/PDF ตรงตามมาตรฐาน</p>
          </div>
          <NuxtLink
            to="/incidents"
            class="text-xs font-bold px-4 py-2 rounded-xl bg-gradient-to-r from-blue-600 to-cyan-500 hover:from-blue-700 hover:to-cyan-600 text-white shadow-md shadow-blue-500/25 flex items-center gap-1.5 transition-all w-fit"
          >
            <span>ดูทั้งหมด ({{ summary.total_incidents }} รายการ)</span>
            <span>&rarr;</span>
          </NuxtLink>
        </div>

        <div v-if="!isLoggedIn" class="p-10 text-center space-y-3">
          <div class="w-12 h-12 mx-auto rounded-2xl bg-blue-100 text-blue-600 flex items-center justify-center">
            <Lock class="w-6 h-6" />
          </div>
          <div class="font-bold text-slate-900">เข้าสู่ระบบเพื่อดูข้อมูลเหตุการณ์รายเคสและดาวน์โหลดรายงาน</div>
          <p class="text-xs text-slate-500">เพื่อคุ้มครองข้อมูลส่วนบุคคล (PDPA) บุคคลทั่วไปสามารถดูได้เฉพาะสถิติภาพรวมด้านบนเท่านั้น</p>
          <NuxtLink to="/login?redirect=/" class="inline-flex items-center gap-1.5 px-4 py-2 rounded-xl bg-gradient-to-r from-blue-600 to-cyan-500 text-white text-xs font-bold shadow-sm">
            <Lock class="w-3.5 h-3.5" />
            <span>เข้าสู่ระบบ</span>
          </NuxtLink>
        </div>
        <div v-else class="overflow-x-auto">
          <table class="w-full text-left text-sm text-slate-600">
            <thead class="bg-slate-50/80 text-[11px] uppercase tracking-wider text-slate-500 border-b border-slate-200">
              <tr>
                <th class="px-5 py-3.5">วันที่เกิดเหตุ</th>
                <th class="px-5 py-3.5">สถานการณ์ / พฤติการณ์</th>
                <th class="px-5 py-3.5">จังหวัด / เขตสุขภาพ</th>
                <th class="px-5 py-3.5 text-center">เสียชีวิต</th>
                <th class="px-5 py-3.5 text-center">บาดเจ็บ</th>
                <th class="px-5 py-3.5 text-center">สถานะตรวจจิตเวช (Step 2)</th>
                <th class="px-5 py-3.5 text-right">ดำเนินการ (Actions)</th>
              </tr>
            </thead>
            <tbody class="divide-y divide-slate-100">
              <tr
                v-for="item in summary.recent_incidents"
                :key="item.id"
                class="hover:bg-slate-50/80 transition-colors group"
              >
                <td class="px-5 py-4 whitespace-nowrap text-xs font-semibold text-slate-700">
                  <div class="font-bold text-slate-800">{{ formatDate(item.incident_date) }}</div>
                  <div class="text-slate-400 font-normal mt-0.5">{{ item.incident_time ? item.incident_time + ' น.' : '-' }}</div>
                </td>
                <td class="px-5 py-4 max-w-sm">
                  <div class="flex items-center gap-2">
                    <NuxtLink :to="`/incidents/${item.id}`" class="font-bold text-slate-900 hover:text-indigo-600 transition-colors line-clamp-1">
                      {{ item.title }}
                    </NuxtLink>
                    <span
                      v-if="item.perpetrator_age !== null && item.perpetrator_age !== undefined && item.perpetrator_age < 18"
                      class="px-1.5 py-0.5 rounded text-[10px] font-extrabold bg-teal-100 text-teal-800 shrink-0 border border-teal-200"
                    >
                      &lt;18 ปี
                    </span>
                    <span
                      v-if="item.verification_status === 'verified'"
                      class="px-1.5 py-0.5 rounded text-[10px] font-extrabold bg-emerald-100 text-emerald-800 shrink-0 border border-emerald-200"
                    >
                      Step 2 แล้ว
                    </span>
                  </div>
                  <div class="text-xs text-slate-400 truncate mt-0.5">
                    {{ item.incident_location || '-' }}
                  </div>
                </td>
                <td class="px-5 py-4 whitespace-nowrap text-xs">
                  <span class="inline-flex items-center px-2 py-0.5 rounded-full bg-slate-100 text-slate-800 font-bold">
                    จังหวัด{{ item.province }}
                  </span>
                  <div class="text-slate-400 text-[11px] mt-0.5">{{ item.health_region }}</div>
                </td>
                <td class="px-5 py-4 text-center whitespace-nowrap">
                  <span
                    class="px-2.5 py-1 rounded-full text-xs font-black inline-block min-w-[28px]"
                    :class="item.total_deaths > 0 ? 'bg-rose-100 text-rose-700 ring-1 ring-rose-200' : 'text-slate-300 font-normal'"
                  >
                    {{ item.total_deaths }}
                  </span>
                </td>
                <td class="px-5 py-4 text-center whitespace-nowrap">
                  <span
                    class="px-2.5 py-1 rounded-full text-xs font-black inline-block min-w-[28px]"
                    :class="item.total_injured > 0 ? 'bg-amber-100 text-amber-700 ring-1 ring-amber-200' : 'text-slate-300 font-normal'"
                  >
                    {{ item.total_injured }}
                  </span>
                </td>
                <!-- Step 2 Verification Status Column -->
                <td class="px-5 py-4 text-center whitespace-nowrap">
                  <span
                    v-if="item.verification_status === 'verified'"
                    class="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-bold bg-emerald-50 text-emerald-700 border border-emerald-200 shadow-2xs"
                    :title="`รับรองโดย: ${item.verified_by_name || 'รพ.จิตเวชขอนแก่น'} (${item.verified_at || ''})`"
                  >
                    <CheckCircle2 class="w-3.5 h-3.5 text-emerald-600" />
                    <span>รับรองแล้ว</span>
                  </span>
                  <span
                    v-else-if="item.perpetrator_age !== null && item.perpetrator_age !== undefined && item.perpetrator_age < 18"
                    class="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-bold bg-teal-50 text-teal-700 border border-teal-200"
                    title="รอเจ้าหน้าที่ ส.เด็กอีสาน ตรวจสอบประวัติในข้อ 4"
                  >
                    <Clock class="w-3.5 h-3.5 text-teal-600" />
                    <span>รอ ส.เด็กอีสาน</span>
                  </span>
                  <span
                    v-else
                    class="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-bold bg-amber-50 text-amber-700 border border-amber-200"
                    title="รอเจ้าหน้าที่ รพ.จิตเวชขอนแก่นราชนครินทร์ ตรวจสอบประวัติในข้อ 4"
                  >
                    <Clock class="w-3.5 h-3.5 text-amber-600" />
                    <span>รอ รพ.จิตเวช</span>
                  </span>
                  <div class="mt-1">
                    <span
                      v-if="item.sat_approval_status === 'approved'"
                      class="inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-[10px] font-bold bg-sky-50 text-sky-700 border border-sky-200"
                      title="หน.ทีม SAT Approve แล้ว พร้อมดาวน์โหลดส่งส่วนกลาง"
                    >
                      ✓ SAT Approve
                    </span>
                    <span
                      v-else
                      class="inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-[10px] font-bold bg-orange-50 text-orange-700 border border-orange-200"
                      title="รอ หน.ทีม SAT (รพจ.ขอนแก่น) กด Approve ก่อนดาวน์โหลด"
                    >
                      รอ SAT Approve
                    </span>
                  </div>
                </td>
                <td class="px-5 py-4 text-right whitespace-nowrap">
                  <div class="flex items-center justify-end gap-1.5">
                    <NuxtLink
                      :to="`/incidents/${item.id}`"
                      class="px-2.5 py-1.5 text-xs font-semibold rounded-xl border border-slate-200 hover:bg-slate-100 text-slate-700 flex items-center gap-1 transition-colors"
                      :title="isLoggedIn ? 'ดูและแก้ไขแบบฟอร์ม (ข้อ 1–11)' : 'ดูรายละเอียดข้อมูล'"
                    >
                      <Edit v-if="isLoggedIn" class="w-3.5 h-3.5 text-blue-600" />
                      <Eye v-else class="w-3.5 h-3.5 text-slate-500" />
                      <span>{{ isLoggedIn ? 'แก้ไข' : 'ดูข้อมูล' }}</span>
                    </NuxtLink>
                    <template v-if="item.sat_approval_status === 'approved'">
                      <button
                        type="button"
                        @click="handleExport(item.id, 'docx')"
                        class="px-2.5 py-1.5 text-xs font-bold rounded-xl bg-blue-50 text-blue-700 hover:bg-blue-100 border border-blue-200/60 flex items-center gap-1 transition-colors"
                        title="ดาวน์โหลด Word ตามแม่แบบ"
                      >
                        <FileText class="w-3.5 h-3.5" />
                        <span>Word</span>
                      </button>
                      <button
                        type="button"
                        @click="handleExport(item.id, 'pdf')"
                        class="px-2.5 py-1.5 text-xs font-bold rounded-xl bg-red-50 text-red-700 hover:bg-red-100 border border-red-200/60 flex items-center gap-1 transition-colors"
                        title="ดาวน์โหลด PDF ตามแม่แบบ"
                      >
                        <FileDown class="w-3.5 h-3.5" />
                        <span>PDF</span>
                      </button>
                    </template>
                    <span
                      v-else
                      class="px-2.5 py-1.5 text-xs font-bold rounded-xl bg-slate-100 text-slate-400 border border-slate-200 flex items-center gap-1 cursor-not-allowed"
                      title="รอ หน.ทีม SAT (รพจ.ขอนแก่น) กด Approve ก่อนดาวน์โหลดส่งส่วนกลาง (PM กบบส.)"
                    >
                      <Lock class="w-3 h-3" />
                      <span>รอ Approve</span>
                    </span>
                    <button
                      v-if="canDeleteIncident(item)"
                      type="button"
                      @click="promptDelete(item)"
                      class="px-2 py-1.5 text-xs font-semibold rounded-xl text-rose-500 hover:bg-rose-50 hover:text-rose-700 transition-colors ml-1"
                      title="ลบข้อมูล"
                    >
                      <Trash2 class="w-4 h-4" />
                    </button>
                  </div>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </template>

    <!-- Delete Confirmation Modal -->
    <ConfirmDeleteModal
      :isOpen="isDeleteModalOpen"
      :itemId="deletingItem?.id"
      :itemTitle="deletingItem?.title"
      :isDeleting="isDeleting"
      @confirm="handleConfirmDelete"
      @cancel="isDeleteModalOpen = false"
    />
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { Plus, Users, Edit, Trash2, FileText, FileDown, CheckCircle, CheckCircle2, Clock, Shield, Calendar, MapPin, Lock, Eye, Activity, Stethoscope, AlertTriangle } from 'lucide-vue-next'
import DashboardStatCards from '~/components/DashboardStatCards.vue'
import DashboardTrendChart from '~/components/DashboardTrendChart.vue'
import DashboardRegionMap from '~/components/DashboardRegionMap.vue'
import DashboardAnalytics from '~/components/DashboardAnalytics.vue'
import DashboardClinicalInsights from '~/components/DashboardClinicalInsights.vue'
import ConfirmDeleteModal from '~/components/ConfirmDeleteModal.vue'
import { useApi } from '~/composables/useApi'
import { useAuth } from '~/composables/useAuth'

const { downloadAuthorizedFile } = useApi()
const { isLoggedIn, isMHC, isChildPsych, isAdmin, isStep2Verifier, canDeleteIncident, token } = useAuth()

const handleExport = async (id, fmt) => {
  try {
    await downloadAuthorizedFile(`/api/incidents/${id}/export/${fmt}`, `SMIV_${id}.${fmt}`, token.value)
  } catch (e) {
    alert(e.message || 'ดาวน์โหลดไม่สำเร็จ')
  }
}


const currentThaiYear = new Date().getFullYear() + 543
const selectedYear = ref(2569)
const selectedProvince = ref('')
const summary = ref(null)
const pending = ref(true)

const handleMapSelectProvince = (prov) => {
  selectedProvince.value = prov
  fetchDashboard()
}

const availableYears = ref([2570, 2569, 2568])
const availableProvinces = ref([])

// Delete modal state
const isDeleteModalOpen = ref(false)
const deletingItem = ref(null)
const isDeleting = ref(false)
const toastMessage = ref('')

const fetchDashboard = async () => {
  pending.value = true
  try {
    const params = new URLSearchParams()
    if (selectedYear.value) params.append('fiscal_year', selectedYear.value)
    if (selectedProvince.value) params.append('province', selectedProvince.value)

    const res = await $fetch(`/api/incidents/dashboard/summary?${params.toString()}`, {
      headers: token.value ? { Authorization: `Bearer ${token.value}` } : {}
    })
    summary.value = res
    if (res.available_fiscal_years && res.available_fiscal_years.length) {
      availableYears.value = res.available_fiscal_years
    }
    if (res.available_provinces) {
      availableProvinces.value = res.available_provinces
    }
  } catch (e) {
    console.error('Error fetching dashboard summary:', e)
  } finally {
    pending.value = false
  }
}

const promptDelete = (item) => {
  if (!isLoggedIn.value) {
    alert('กรุณาเข้าสู่ระบบก่อนลบข้อมูล')
    navigateTo('/login?redirect=/')
    return
  }
  deletingItem.value = item
  isDeleteModalOpen.value = true
}

const handleConfirmDelete = async () => {
  if (!deletingItem.value) return
  if (!isLoggedIn.value) {
    alert('กรุณาเข้าสู่ระบบก่อนลบข้อมูล')
    return
  }
  isDeleting.value = true
  try {
    await $fetch(`/api/incidents/${deletingItem.value.id}`, {
      method: 'DELETE'
    })
    isDeleteModalOpen.value = false
    toastMessage.value = `ลบเหตุการณ์ "${deletingItem.value.title}" เรียบร้อยแล้ว`
    setTimeout(() => { toastMessage.value = '' }, 4000)
    await fetchDashboard()
  } catch (e) {
    alert('เกิดข้อผิดพลาดในการลบ: ' + e.message)
  } finally {
    isDeleting.value = false
    deletingItem.value = null
  }
}

onMounted(() => {
  fetchDashboard()
})

const formatDate = (dateStr) => {
  if (!dateStr) return '-'
  const parts = dateStr.split('-')
  if (parts.length === 3) {
    return `${parts[2]}/${parts[1]}/${parseInt(parts[0]) + 543}`
  }
  return dateStr
}
</script>
