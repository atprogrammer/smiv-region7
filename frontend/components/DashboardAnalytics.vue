<template>
  <div class="grid grid-cols-1 lg:grid-cols-12 gap-6">
    <!-- Left Column: Province Distribution (7 cols) -->
    <div class="lg:col-span-7 glass-card p-6 flex flex-col justify-between">
      <div>
        <div class="flex items-center justify-between pb-4 border-b border-slate-100/80">
          <div class="flex items-center gap-2.5">
            <div class="w-9 h-9 rounded-xl bg-gradient-to-tr from-sky-500 to-blue-600 text-white shadow-lg shadow-sky-500/25 flex items-center justify-center">
              <MapPin class="w-4 h-4" />
            </div>
            <div>
              <h3 class="font-bold text-slate-900 text-base">สถิติการเกิดเหตุแยกรายจังหวัด</h3>
              <p class="text-xs text-slate-500">เรียงตามจำนวนเหตุการณ์สูงสุดในเขตสุขภาพที่ 7</p>
            </div>
          </div>
          <span class="text-xs font-semibold px-2.5 py-1 rounded-full bg-slate-100 text-slate-600">
            4 จังหวัด
          </span>
        </div>

        <div class="mt-4 space-y-3">
          <div
            v-for="(prov, idx) in provinceData"
            :key="prov.province"
            class="p-3.5 rounded-xl bg-slate-50/70 hover:bg-sky-50/60 hover:border-sky-200 transition-all duration-200 border border-slate-100/90 group"
          >
            <div class="flex items-center justify-between mb-2">
              <div class="flex items-center gap-2.5">
                <!-- Rank Badge -->
                <span
                  class="w-6 h-6 rounded-lg text-xs font-black flex items-center justify-center shadow-xs"
                  :class="idx === 0 ? 'bg-amber-400 text-amber-950 ring-2 ring-amber-200' : (idx === 1 ? 'bg-slate-300 text-slate-800' : (idx === 2 ? 'bg-amber-600/30 text-amber-900' : 'bg-slate-100 text-slate-600'))"
                >
                  {{ idx + 1 }}
                </span>
                <span class="font-extrabold text-slate-800 text-sm group-hover:text-sky-700 transition-colors">
                  จังหวัด{{ prov.province }}
                </span>
              </div>

              <!-- Stats Pill Badges -->
              <div class="flex items-center gap-2 sm:gap-3 text-xs">
                <span class="px-2 py-0.5 rounded-full bg-rose-50 text-rose-700 border border-rose-100 font-bold">
                  เสียชีวิต {{ prov.deaths }}
                </span>
                <span class="px-2 py-0.5 rounded-full bg-amber-50 text-amber-700 border border-amber-100 font-bold">
                  บาดเจ็บ {{ prov.injured }}
                </span>
                <span class="font-black text-slate-900 text-sm min-w-[50px] text-right">
                  {{ prov.incident_count }} <span class="font-normal text-slate-500 text-xs">เหตุ</span>
                </span>
              </div>
            </div>

            <!-- Progress Bar with Percentage (Distinct color per rank) -->
            <div class="flex items-center gap-3">
              <div class="w-full bg-blue-100/70 h-2.5 rounded-full overflow-hidden">
                <div
                  class="h-full rounded-full transition-all duration-700"
                  :class="idx === 0 ? 'bg-gradient-to-r from-rose-500 to-orange-400' : (idx === 1 ? 'bg-gradient-to-r from-blue-500 to-cyan-400' : (idx === 2 ? 'bg-gradient-to-r from-violet-500 to-indigo-400' : 'bg-gradient-to-r from-emerald-500 to-teal-400'))"
                  :style="{ width: `${totalIncidents ? (prov.incident_count / maxCount) * 100 : 0}%` }"
                ></div>
              </div>
              <span class="text-[11px] font-bold text-slate-500 min-w-[32px] text-right">
                {{ totalIncidents ? Math.round((prov.incident_count / totalIncidents) * 100) : 0 }}%
              </span>
            </div>
          </div>

          <div v-if="!provinceData || provinceData.length === 0" class="text-center py-8 text-slate-400 text-xs">
            ไม่มีข้อมูลสถิติจังหวัด
          </div>
        </div>
      </div>

      <div class="mt-4 pt-3 border-t border-slate-100 flex items-center justify-between text-xs text-slate-500">
        <span>เขตสุขภาพที่ 7 (ร้อยแก่นสารสินธุ์)</span>
        <span class="font-semibold text-slate-700">รวมเกิดเหตุสะสม {{ totalIncidents }} เหตุการณ์</span>
      </div>
    </div>

    <!-- Right Column: Time of Day Distribution (5 cols) -->
    <div class="lg:col-span-5 glass-card p-6 flex flex-col justify-between">
      <div>
        <div class="flex items-center justify-between pb-4 border-b border-slate-100/80">
          <div class="flex items-center gap-2.5">
            <div class="w-9 h-9 rounded-xl bg-gradient-to-tr from-indigo-500 to-violet-500 text-white shadow-lg shadow-indigo-500/25 flex items-center justify-center">
              <Clock class="w-4 h-4" />
            </div>
            <div>
              <h3 class="font-bold text-blue-950 text-base">ช่วงเวลาที่เกิดเหตุ (Time Slots)</h3>
              <p class="text-xs text-slate-500">วิเคราะห์พฤติการณ์เวลาและความเสี่ยง</p>
            </div>
          </div>
          <span class="text-xs text-blue-600 font-semibold bg-blue-50 px-2 py-0.5 rounded-full border border-blue-100">4 ห้วงเวลา</span>
        </div>

        <div class="mt-4 grid grid-cols-1 sm:grid-cols-2 gap-3">
          <div
            v-for="slot in timeSlotData"
            :key="slot.slot_name"
            class="p-4 rounded-xl border hover:shadow-md transition-all duration-200 flex flex-col justify-between relative overflow-hidden group"
            :class="getTimeSlotStyle(slot.slot_name).card"
          >
            <div class="flex items-center justify-between">
              <div class="flex items-center gap-2">
                <div
                  class="w-7 h-7 rounded-lg flex items-center justify-center shrink-0 text-white shadow-xs"
                  :class="getTimeSlotStyle(slot.slot_name).bg"
                >
                  <component :is="getTimeSlotIcon(slot.slot_name)" class="w-4 h-4" />
                </div>
                <span class="text-xs font-bold text-slate-800">{{ slot.slot_name }}</span>
              </div>
              <span class="text-[10px] font-semibold text-slate-500 bg-white border border-blue-100 px-1.5 py-0.5 rounded-md">
                {{ slot.time_range }}
              </span>
            </div>

            <div class="mt-3 flex items-baseline justify-between">
              <span class="text-2xl font-black text-blue-950 group-hover:text-blue-600 transition-colors">
                {{ slot.count }}
              </span>
              <span class="text-xs font-extrabold px-2 py-0.5 rounded-full" :class="getTimeSlotStyle(slot.slot_name).badge">
                {{ slot.percentage }}%
              </span>
            </div>

            <!-- Progress line -->
            <div class="mt-2 w-full bg-blue-100/60 h-1.5 rounded-full overflow-hidden">
              <div
                class="h-full rounded-full transition-all duration-500"
                :class="getTimeSlotStyle(slot.slot_name).bar"
                :style="{ width: `${slot.percentage}%` }"
              ></div>
            </div>
          </div>
        </div>
      </div>

      <div class="mt-4 p-3.5 bg-gradient-to-r from-blue-50/90 to-sky-50/90 rounded-xl border border-blue-100 text-xs text-blue-950 leading-relaxed flex items-start gap-2.5">
        <Sparkles class="w-4 h-4 text-blue-600 shrink-0 mt-0.5" />
        <div>
          <strong class="font-bold text-blue-900">ข้อสังเกตเชิงเฝ้าระวัง:</strong>
          สถิติช่วงเวลาช่วยให้ทีมฉุกเฉิน MCATT และฝ่ายปกครองสามารถวางแผนจัดกำลังเฝ้าระวังเชิงรุกในห้วงเวลาที่มีความเสี่ยงสูงได้อย่างตรงจุด
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { MapPin, Clock, MoonStar, Sunrise, Sun, CloudMoon, Sparkles } from 'lucide-vue-next'

const props = defineProps({
  provinceData: {
    type: Array,
    default: () => []
  },
  timeSlotData: {
    type: Array,
    default: () => []
  },
  totalIncidents: {
    type: Number,
    default: 0
  }
})

const maxCount = computed(() => {
  if (!props.provinceData || props.provinceData.length === 0) return 1
  return Math.max(...props.provinceData.map(p => p.incident_count || 0), 1)
})

const getTimeSlotIcon = (slotName) => {
  if (slotName.includes('ดึก')) return MoonStar
  if (slotName.includes('เช้า')) return Sunrise
  if (slotName.includes('บ่าย')) return Sun
  return CloudMoon
}

const getTimeSlotStyle = (slotName) => {
  if (slotName.includes('ดึก')) {
    return {
      card: 'bg-gradient-to-br from-indigo-50/95 via-white to-blue-50/70 border-indigo-200/80',
      bg: 'bg-gradient-to-tr from-indigo-600 to-violet-500',
      badge: 'bg-indigo-100 text-indigo-800 border border-indigo-200',
      bar: 'bg-gradient-to-r from-indigo-600 to-violet-500'
    }
  }
  if (slotName.includes('เช้า')) {
    return {
      card: 'bg-gradient-to-br from-amber-50/95 via-white to-sky-50/70 border-amber-200/80',
      bg: 'bg-gradient-to-tr from-amber-500 to-orange-400',
      badge: 'bg-amber-100 text-amber-800 border border-amber-200',
      bar: 'bg-gradient-to-r from-amber-400 to-sky-400'
    }
  }
  if (slotName.includes('บ่าย')) {
    return {
      card: 'bg-gradient-to-br from-yellow-50/95 via-white to-orange-50/70 border-yellow-200/90',
      bg: 'bg-gradient-to-tr from-amber-400 to-orange-500',
      badge: 'bg-yellow-100 text-amber-800 border border-yellow-200',
      bar: 'bg-gradient-to-r from-yellow-400 to-orange-500'
    }
  }
  return {
    card: 'bg-gradient-to-br from-blue-50/95 via-white to-violet-50/70 border-blue-200/80',
    bg: 'bg-gradient-to-tr from-blue-600 to-indigo-500',
    badge: 'bg-blue-100 text-blue-800 border border-blue-200',
    bar: 'bg-gradient-to-r from-blue-600 to-violet-500'
  }
}
</script>
