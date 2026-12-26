<template>
  <div class="space-y-4">
    <!-- Top 4 Primary KPI Cards -->
    <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
      <!-- 1. Total Incidents Card -->
      <div class="relative overflow-hidden rounded-3xl bg-gradient-to-br from-indigo-700 via-blue-600 to-cyan-500 text-white p-5 border border-white/25 shadow-[0_16px_40px_-12px_rgba(37,99,235,0.45)] hover:-translate-y-0.5 hover:shadow-2xl transition-all duration-300 group">
        <div class="absolute -right-10 -top-10 w-36 h-36 bg-white/20 rounded-full blur-2xl group-hover:scale-125 transition-transform duration-500 pointer-events-none"></div>

        <div class="relative z-10 flex items-center justify-between">
          <span class="text-xs font-bold text-sky-100 tracking-wide uppercase">สถานการณ์ภาพรวม</span>
          <div class="p-2 bg-white/20 text-white rounded-xl border border-white/25">
            <Activity class="w-4 h-4" />
          </div>
        </div>

        <div class="relative z-10 mt-3 flex items-baseline justify-between">
          <div>
            <div class="text-4xl sm:text-5xl font-black text-white tracking-tight">
              {{ summary.total_incidents || 0 }}
            </div>
            <span class="text-xs font-semibold text-sky-100/90">เหตุการณ์ปีงบ {{ summary.fiscal_year }}</span>
          </div>
          <span class="inline-flex items-center gap-1 text-[11px] font-bold px-2 py-0.5 rounded-full bg-white/20 text-white border border-white/30">
            <span class="w-1.5 h-1.5 rounded-full bg-emerald-300 animate-pulse"></span>
            {{ summary.selected_province ? summary.selected_province : 'เขตสุขภาพที่ 7' }}
          </span>
        </div>

        <div class="relative z-10 mt-4 pt-2.5 border-t border-white/20 flex items-center justify-between text-[11px] text-sky-100/85 font-medium">
          <span>รอบปีงบประมาณ:</span>
          <span class="text-white font-semibold">1 ต.ค. {{ summary.fiscal_year - 1 }} - 30 ก.ย. {{ summary.fiscal_year }}</span>
        </div>
      </div>

      <!-- 2. Total Deaths Card (Aurora Glass) -->
      <div class="glass-card relative overflow-hidden p-5 hover:-translate-y-0.5 hover:shadow-xl flex flex-col justify-between">
        <div class="absolute -right-8 -top-8 w-24 h-24 bg-rose-400/20 rounded-full blur-2xl pointer-events-none"></div>
        <div class="relative z-10 flex items-center justify-between">
          <span class="text-xs font-bold text-rose-700 uppercase tracking-wide">ผู้เสียชีวิตสะสม</span>
          <div class="p-2.5 bg-gradient-to-tr from-rose-500 to-pink-500 text-white rounded-xl shadow-lg shadow-rose-500/30">
            <UserX class="w-4 h-4" />
          </div>
        </div>

        <div class="mt-3 flex items-baseline justify-between">
          <div>
            <span class="text-3xl sm:text-4xl font-black text-rose-600 tracking-tight">{{ summary.total_deaths || 0 }}</span>
            <span class="ml-1 text-xs font-bold text-slate-400">ราย</span>
          </div>
          <span class="text-xs font-extrabold px-2 py-0.5 rounded-full bg-rose-50 text-rose-700 border border-rose-200">
            อัตรา {{ summary.casualty_overview?.fatality_rate || 0 }}%
          </span>
        </div>

        <div class="mt-3 space-y-1 text-[11px] text-slate-500">
          <div class="flex justify-between">
            <span>ประชาชน: <strong class="text-rose-700">{{ publicDeaths }}</strong></span>
            <span>ผู้ก่อเหตุ: <strong class="text-slate-800">{{ perpDeaths }}</strong></span>
          </div>
          <div class="w-full h-1.5 bg-slate-100 rounded-full overflow-hidden flex">
            <div class="h-full bg-rose-500" :style="{ width: `${summary.total_deaths ? (publicDeaths / summary.total_deaths) * 100 : 0}%` }"></div>
            <div class="h-full bg-slate-500" :style="{ width: `${summary.total_deaths ? (perpDeaths / summary.total_deaths) * 100 : 0}%` }"></div>
            <div class="h-full bg-sky-500" :style="{ width: `${summary.total_deaths ? (staffDeaths / summary.total_deaths) * 100 : 0}%` }"></div>
          </div>
        </div>

        <div class="mt-3 pt-2.5 border-t border-slate-100 flex items-center justify-between text-[11px] text-slate-500 font-medium">
          <span>บุคลากร/เจ้าหน้าที่:</span>
          <span class="font-bold text-slate-700">{{ staffDeaths }} ราย</span>
        </div>
      </div>

      <!-- 3. Total Injured Card (Aurora Glass) -->
      <div class="glass-card relative overflow-hidden p-5 hover:-translate-y-0.5 hover:shadow-xl flex flex-col justify-between">
        <div class="absolute -right-8 -top-8 w-24 h-24 bg-amber-400/20 rounded-full blur-2xl pointer-events-none"></div>
        <div class="relative z-10 flex items-center justify-between">
          <span class="text-xs font-bold text-amber-700 uppercase tracking-wide">ผู้บาดเจ็บสะสม</span>
          <div class="p-2.5 bg-gradient-to-tr from-amber-500 to-orange-500 text-white rounded-xl shadow-lg shadow-amber-500/30">
            <HeartPulse class="w-4 h-4" />
          </div>
        </div>

        <div class="mt-3 flex items-baseline justify-between">
          <div>
            <span class="text-3xl sm:text-4xl font-black text-amber-600 tracking-tight">{{ summary.total_injured || 0 }}</span>
            <span class="ml-1 text-xs font-bold text-slate-400">ราย</span>
          </div>
          <span class="text-xs font-bold px-2 py-0.5 rounded-full bg-amber-50 text-amber-700 border border-amber-200">
            เฉลี่ย {{ avgInjuredPerIncident }} / เหตุ
          </span>
        </div>

        <div class="mt-3 space-y-1 text-[11px] text-slate-500">
          <div class="flex justify-between">
            <span>ประชาชน: <strong class="text-amber-700">{{ publicInjured }}</strong></span>
            <span>ผู้ก่อเหตุ: <strong class="text-slate-800">{{ perpInjured }}</strong></span>
          </div>
          <div class="w-full h-1.5 bg-slate-100 rounded-full overflow-hidden flex">
            <div class="h-full bg-amber-500" :style="{ width: `${summary.total_injured ? (publicInjured / summary.total_injured) * 100 : 0}%` }"></div>
            <div class="h-full bg-slate-500" :style="{ width: `${summary.total_injured ? (perpInjured / summary.total_injured) * 100 : 0}%` }"></div>
            <div class="h-full bg-sky-500" :style="{ width: `${summary.total_injured ? (staffInjured / summary.total_injured) * 100 : 0}%` }"></div>
          </div>
        </div>

        <div class="mt-3 pt-2.5 border-t border-slate-100 flex items-center justify-between text-[11px] text-slate-500 font-medium">
          <span>บุคลากร/เจ้าหน้าที่:</span>
          <span class="font-bold text-amber-600">{{ staffInjured }} ราย</span>
        </div>
      </div>

      <!-- 4. Impact & Referral Card (Aurora Glass) -->
      <div class="glass-card relative overflow-hidden p-5 hover:-translate-y-0.5 hover:shadow-xl flex flex-col justify-between">
        <div class="absolute -right-8 -top-8 w-24 h-24 bg-teal-400/20 rounded-full blur-2xl pointer-events-none"></div>
        <div class="relative z-10 flex items-center justify-between">
          <span class="text-xs font-bold text-teal-700 uppercase tracking-wide">เหตุที่มีผู้ได้รับผลกระทบ</span>
          <div class="p-2.5 bg-gradient-to-tr from-emerald-500 to-teal-400 text-white rounded-xl shadow-lg shadow-teal-500/30">
            <Activity class="w-4 h-4" />
          </div>
        </div>

        <div class="mt-3 flex items-baseline justify-between">
          <div>
            <span class="text-3xl sm:text-4xl font-black text-emerald-600 tracking-tight">{{ summary.property_damage_count || 0 }}</span>
            <span class="ml-1 text-xs font-bold text-slate-500">เหตุการณ์</span>
          </div>
          <span class="text-xs font-extrabold px-2.5 py-0.5 rounded-full bg-emerald-50 text-emerald-700 border border-emerald-200">
            {{ summary.casualty_overview?.impact_incident_rate || 0 }}%
          </span>
        </div>

        <div class="mt-3 space-y-1">
          <div class="flex justify-between text-[11px] text-slate-600">
            <span>สัดส่วนเหตุที่มีผลกระทบ</span>
            <span class="font-bold text-emerald-700">{{ summary.casualty_overview?.impact_incident_rate || 0 }}%</span>
          </div>
          <div class="w-full h-1.5 bg-emerald-100 rounded-full overflow-hidden">
            <div class="h-full bg-gradient-to-r from-emerald-500 to-teal-400 rounded-full transition-all duration-500" :style="{ width: `${summary.casualty_overview?.impact_incident_rate || 0}%` }"></div>
          </div>
        </div>

        <div class="mt-3 pt-2.5 border-t border-slate-100 flex items-center justify-between text-[11px] text-slate-500 font-medium">
          <span>Admit: <strong class="text-slate-800">{{ summary.casualty_overview?.total_admit || 0 }}</strong> ราย</span>
          <span>Refer: <strong class="text-sky-600">{{ summary.casualty_overview?.total_refer || 0 }}</strong> ราย</span>
        </div>
      </div>
    </div>

    <!-- Final Approve Workflow Status Cards (Unified Flow + รพจ.ขอนแก่น Final Gate) -->
    <div class="grid grid-cols-1 md:grid-cols-3 gap-4">
      <div class="glass-card relative overflow-hidden p-4 flex items-center justify-between gap-3 border border-amber-200/80 bg-gradient-to-br from-amber-50/90 via-white/80 to-orange-50/70 hover:-translate-y-0.5 hover:shadow-lg transition-all duration-300">
        <div class="absolute -right-6 -top-6 w-20 h-20 bg-amber-300/25 rounded-full blur-2xl pointer-events-none"></div>
        <div class="relative z-10 flex items-center gap-3 min-w-0">
          <div class="w-11 h-11 rounded-xl bg-gradient-to-tr from-amber-500 to-orange-500 text-white flex items-center justify-center shadow-md shadow-amber-500/25 shrink-0">
            <Clock class="w-5 h-5" />
          </div>
          <div class="min-w-0">
            <div class="text-xs sm:text-sm font-extrabold text-amber-950 truncate">รอ รพจ.ขอนแก่น Approve ครั้งสุดท้าย</div>
            <div class="text-[11px] text-amber-700/90 mt-0.5 leading-snug">รอตรวจสอบความถูกต้องก่อนส่งออก Word/PDF</div>
          </div>
        </div>
        <div class="relative z-10 text-right shrink-0 pl-2">
          <div class="text-3xl font-black text-amber-700 leading-none">{{ summary.sat_pending_count || 0 }}</div>
          <span class="text-[10px] font-bold text-amber-700 uppercase">เหตุ</span>
        </div>
      </div>

      <div class="glass-card relative overflow-hidden p-4 flex items-center justify-between gap-3 border border-sky-200/90 bg-gradient-to-br from-sky-50/90 via-white/85 to-blue-50/80 hover:-translate-y-0.5 hover:shadow-lg transition-all duration-300">
        <div class="absolute -right-6 -top-6 w-20 h-20 bg-sky-300/30 rounded-full blur-2xl pointer-events-none"></div>
        <div class="relative z-10 flex items-center gap-3 min-w-0">
          <div class="w-11 h-11 rounded-xl bg-gradient-to-tr from-blue-600 to-sky-500 text-white flex items-center justify-center shadow-md shadow-blue-500/25 shrink-0">
            <BadgeCheck class="w-5 h-5" />
          </div>
          <div class="min-w-0">
            <div class="text-xs sm:text-sm font-extrabold text-blue-950 truncate">ผ่านการ Approve แล้ว (พร้อมส่งส่วนกลาง)</div>
            <div class="text-[11px] text-blue-700/90 mt-0.5 leading-snug">รพ.จิตเวชขอนแก่นฯ ยืนยันแล้ว ส่งออก Word/PDF ได้</div>
          </div>
        </div>
        <div class="relative z-10 text-right shrink-0 pl-2">
          <div class="text-3xl font-black text-blue-700 leading-none">{{ summary.sat_approved_count || 0 }}</div>
          <span class="text-[10px] font-bold text-blue-600 uppercase">พร้อมส่ง</span>
        </div>
      </div>

      <div class="glass-card relative overflow-hidden p-4 flex items-center justify-between gap-3 border border-teal-200/80 bg-gradient-to-br from-teal-50/90 via-white/80 to-cyan-50/70 hover:-translate-y-0.5 hover:shadow-lg transition-all duration-300">
        <div class="absolute -right-6 -top-6 w-20 h-20 bg-teal-300/25 rounded-full blur-2xl pointer-events-none"></div>
        <div class="relative z-10 flex items-center gap-3 min-w-0">
          <div class="w-11 h-11 rounded-xl bg-gradient-to-tr from-teal-600 to-cyan-500 text-white flex items-center justify-center shadow-md shadow-teal-500/25 shrink-0">
            <UserCheck class="w-5 h-5" />
          </div>
          <div class="min-w-0">
            <div class="text-xs sm:text-sm font-extrabold text-teal-950 truncate">เคสเด็กและเยาวชน (อายุ &lt; 18 ปี)</div>
            <div class="text-[11px] text-teal-700/90 mt-0.5 leading-snug">กลุ่มเปราะบางเด็กและเยาวชน (ส.เด็กอีสาน)</div>
          </div>
        </div>
        <div class="relative z-10 text-right shrink-0 pl-2">
          <div class="text-3xl font-black text-teal-700 leading-none">{{ summary.under18_count || 0 }}</div>
          <span class="text-[10px] font-bold text-teal-700 uppercase">เหตุ</span>
        </div>
      </div>
    </div>

    <!-- Secondary Executive Medical Disposition Ribbon (Aurora Frosted Glass) -->
    <div class="glass-card p-5 grid grid-cols-2 lg:grid-cols-4 gap-4 text-center divide-y lg:divide-y-0 lg:divide-x divide-slate-200/60">
      <div class="pt-2 lg:pt-0 flex flex-col justify-center">
        <div class="text-[11px] text-slate-500 font-bold uppercase tracking-wide">ผู้ได้รับผลกระทบรวม</div>
        <div class="text-3xl font-black mt-1 flex items-baseline justify-center gap-1.5">
          <span class="bg-clip-text text-transparent bg-gradient-to-r from-blue-700 to-indigo-600">{{ summary.casualty_overview?.total_casualties || 0 }}</span>
          <span class="text-xs font-medium text-slate-400">ราย</span>
        </div>
        <div class="text-[11px] text-slate-500 mt-0.5">รวมเสียชีวิต + บาดเจ็บสะสม</div>
      </div>

      <div class="pt-2 lg:pt-0 flex flex-col justify-center">
        <div class="text-[11px] text-slate-500 font-bold uppercase tracking-wide">รักษารพ. / สังเกตอาการ</div>
        <div class="text-3xl font-black mt-1 flex items-baseline justify-center gap-2">
          <span class="bg-clip-text text-transparent bg-gradient-to-r from-sky-600 to-cyan-500">{{ summary.casualty_overview?.total_hospital_treat || 0 }}</span>
          <span class="text-slate-300 text-base">/</span>
          <span class="bg-clip-text text-transparent bg-gradient-to-r from-amber-500 to-orange-500">{{ summary.casualty_overview?.total_observe || 0 }}</span>
        </div>
        <div class="text-[11px] text-slate-500 mt-0.5">รักษารพ. {{ summary.casualty_overview?.total_hospital_treat || 0 }} &bull; Observe {{ summary.casualty_overview?.total_observe || 0 }}</div>
      </div>

      <div class="pt-2 lg:pt-0 flex flex-col justify-center">
        <div class="text-[11px] text-slate-500 font-bold uppercase tracking-wide">Admit / Refer</div>
        <div class="text-3xl font-black mt-1 flex items-baseline justify-center gap-2">
          <span class="bg-clip-text text-transparent bg-gradient-to-r from-rose-600 to-pink-500">{{ summary.casualty_overview?.total_admit || 0 }}</span>
          <span class="text-slate-300 text-base">/</span>
          <span class="bg-clip-text text-transparent bg-gradient-to-r from-indigo-600 to-violet-500">{{ summary.casualty_overview?.total_refer || 0 }}</span>
        </div>
        <div class="text-[11px] text-slate-500 mt-0.5">นอน รพ. {{ summary.casualty_overview?.total_admit || 0 }} &bull; ส่งต่อ {{ summary.casualty_overview?.total_refer || 0 }} ราย</div>
      </div>

      <div class="pt-2 lg:pt-0 flex flex-col justify-center">
        <div class="text-[11px] text-slate-500 font-bold uppercase tracking-wide">จำหน่ายกลับบ้าน (D/C)</div>
        <div class="text-3xl font-black mt-1 flex items-baseline justify-center gap-1.5">
          <span class="bg-clip-text text-transparent bg-gradient-to-r from-emerald-600 to-teal-500">{{ summary.casualty_overview?.total_dc || 0 }}</span>
          <span class="text-xs font-medium text-slate-400">ราย</span>
        </div>
        <div class="text-[11px] text-teal-700 mt-0.5 font-semibold">อัตราเสียชีวิต {{ summary.casualty_overview?.fatality_rate || 0 }}%</div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { UserX, HeartPulse, Activity, Clock, UserCheck, BadgeCheck } from 'lucide-vue-next'

const props = defineProps({
  summary: {
    type: Object,
    required: true,
    default: () => ({})
  }
})

const getGroup = (name) => props.summary.impact_breakdown?.find(g => g.group_name === name) || {}

const publicDeaths = computed(() => getGroup('ประชาชน').deaths_total || 0)
const perpDeaths = computed(() => getGroup('ผู้ก่อเหตุ').deaths_total || 0)
const staffDeaths = computed(() =>
  (getGroup('บุคลากรกรมสุขภาพจิต').deaths_total || 0) + (getGroup('เจ้าหน้าที่หน่วยงานอื่น').deaths_total || 0)
)

const publicInjured = computed(() => getGroup('ประชาชน').injured_total || 0)
const perpInjured = computed(() => getGroup('ผู้ก่อเหตุ').injured_total || 0)
const staffInjured = computed(() =>
  (getGroup('บุคลากรกรมสุขภาพจิต').injured_total || 0) + (getGroup('เจ้าหน้าที่หน่วยงานอื่น').injured_total || 0)
)

const avgInjuredPerIncident = computed(() => {
  if (!props.summary.total_incidents) return '0.0'
  return ((props.summary.total_injured || 0) / props.summary.total_incidents).toFixed(1)
})
</script>
