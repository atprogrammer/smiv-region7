<template>
  <div class="space-y-6">
    <!-- Row 0: Perpetrator Demographics (Gender & Age Group) -->
    <div class="grid grid-cols-1 lg:grid-cols-12 gap-6">
      <!-- สัดส่วนเพศผู้ก่อเหตุ -->
      <div class="lg:col-span-5 glass-card p-6 flex flex-col justify-between">
        <div>
          <div class="flex items-center justify-between pb-4 border-b border-slate-100/80">
            <div class="flex items-center gap-2.5">
              <div class="w-9 h-9 rounded-xl bg-gradient-to-tr from-sky-500 to-blue-600 text-white shadow-lg shadow-sky-500/25 flex items-center justify-center">
                <Users class="w-4 h-4" />
              </div>
              <div>
                <h3 class="font-bold text-slate-900 text-base">สัดส่วนเพศผู้ก่อเหตุ</h3>
                <p class="text-xs text-slate-500">จำแนกตามเพศจากข้อมูลเหตุการณ์</p>
              </div>
            </div>
          </div>

          <div class="mt-5 space-y-4">
            <!-- Stacked Horizontal Bar -->
            <div class="w-full h-4 bg-slate-100 rounded-full overflow-hidden flex shadow-inner">
              <div
                v-for="g in genderData"
                :key="g.key"
                class="h-full transition-all duration-500"
                :class="g.key === 'male' ? 'bg-sky-500' : (g.key === 'female' ? 'bg-rose-400' : 'bg-slate-300')"
                :style="{ width: `${g.percentage}%` }"
                :title="`${g.label}: ${g.count} ราย (${g.percentage}%)`"
              ></div>
            </div>

            <div class="grid grid-cols-3 gap-2.5">
              <div
                v-for="g in genderData"
                :key="g.key"
                class="p-3 rounded-xl border text-center"
                :class="g.key === 'male' ? 'bg-sky-50/70 border-sky-200' : (g.key === 'female' ? 'bg-rose-50/70 border-rose-200' : 'bg-slate-50 border-slate-200')"
              >
                <div class="text-xs font-bold" :class="g.key === 'male' ? 'text-sky-800' : (g.key === 'female' ? 'text-rose-800' : 'text-slate-600')">
                  {{ g.label }}
                </div>
                <div class="text-2xl font-black mt-1" :class="g.key === 'male' ? 'text-sky-600' : (g.key === 'female' ? 'text-rose-600' : 'text-slate-600')">
                  {{ g.count }}
                </div>
                <div class="text-[11px] font-bold text-slate-500 mt-0.5">{{ g.percentage }}%</div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- สัดส่วนช่วงอายุผู้ก่อเหตุ -->
      <div class="lg:col-span-7 glass-card p-6">
        <div class="flex items-center justify-between pb-4 border-b border-slate-100/80">
          <div class="flex items-center gap-2.5">
            <div class="w-9 h-9 rounded-xl bg-gradient-to-tr from-teal-500 to-emerald-400 text-white shadow-lg shadow-teal-500/25 flex items-center justify-center">
              <BarChart3 class="w-4 h-4" />
            </div>
            <div>
              <h3 class="font-bold text-slate-900 text-base">สัดส่วนช่วงอายุผู้ก่อเหตุ</h3>
              <p class="text-xs text-slate-500">จำแนกตามกลุ่มวัย (กลุ่ม &lt; 18 ปี รับผิดชอบโดย ส.เด็กอีสาน)</p>
            </div>
          </div>
        </div>

        <div class="mt-4 space-y-3">
          <div v-for="age in ageGroupData" :key="age.key" class="space-y-1">
            <div class="flex items-center justify-between text-xs">
              <span class="font-semibold" :class="age.key === 'under18' ? 'text-teal-800 font-bold' : 'text-slate-700'">
                {{ age.label }}
              </span>
              <span class="font-bold text-slate-900">
                {{ age.count }} <span class="text-slate-400 font-normal">ราย ({{ age.percentage }}%)</span>
              </span>
            </div>
            <div class="w-full h-2.5 bg-slate-100 rounded-full overflow-hidden">
              <div
                class="h-full rounded-full transition-all duration-500"
                :class="age.key === 'under18'
                  ? 'bg-gradient-to-r from-teal-500 to-emerald-400'
                  : (age.key === '18_29'
                    ? 'bg-gradient-to-r from-sky-500 to-cyan-400'
                    : (age.key === '30_44'
                      ? 'bg-gradient-to-r from-blue-600 to-indigo-500'
                      : (age.key === '45_59'
                        ? 'bg-gradient-to-r from-violet-500 to-purple-500'
                        : (age.key === '60_plus'
                          ? 'bg-gradient-to-r from-amber-500 to-orange-400'
                          : 'bg-slate-300'))))"
                :style="{ width: `${maxAge ? (age.count / maxAge) * 100 : 0}%` }"
              ></div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Row 1: Section 4 (Perpetrator History) + Section 5 (Trigger Factors) -->
    <div class="grid grid-cols-1 lg:grid-cols-12 gap-6">
      <!-- Section 4: ประวัติผู้ก่อเหตุ -->
      <div class="lg:col-span-6 glass-card p-6">
        <div class="flex items-center justify-between pb-4 border-b border-slate-100/80">
          <div class="flex items-center gap-2.5">
            <div class="w-9 h-9 rounded-xl bg-gradient-to-tr from-purple-600 to-indigo-600 text-white shadow-lg shadow-purple-500/25 flex items-center justify-center">
              <Brain class="w-4 h-4" />
            </div>
            <div>
              <h3 class="font-bold text-slate-900 text-base">ประวัติผู้ก่อเหตุ (ข้อ 4)</h3>
              <p class="text-xs text-slate-500">ผลการตรวจสอบประวัติโรคจิตเวชและสารเสพติด (Step 2)</p>
            </div>
          </div>
          <span class="text-xs font-bold px-2.5 py-1 rounded-full bg-purple-50 text-purple-700 border border-purple-100">
            รพ.จิตเวชขอนแก่นฯ
          </span>
        </div>

        <div class="mt-4 space-y-3">
          <div v-for="item in perpHistory" :key="item.key" class="space-y-1">
            <div class="flex items-center justify-between text-xs">
              <span class="font-semibold text-slate-700 truncate pr-2">{{ item.label }}</span>
              <span class="font-bold text-slate-900 whitespace-nowrap">
                {{ item.count }} <span class="text-slate-400 font-normal">({{ item.percentage }}%)</span>
              </span>
            </div>
            <div class="w-full h-2 bg-slate-100 rounded-full overflow-hidden">
              <div
                class="h-full rounded-full transition-all duration-500"
                :class="historyBarColor(item.key)"
                :style="{ width: `${item.percentage}%` }"
              ></div>
            </div>
          </div>
        </div>
      </div>

      <!-- Section 5: ปัจจัยกระตุ้นการก่อเหตุความรุนแรง -->
      <div class="lg:col-span-6 glass-card p-6">
        <div class="flex items-center justify-between pb-4 border-b border-slate-100/80">
          <div class="flex items-center gap-2.5">
            <div class="w-9 h-9 rounded-xl bg-gradient-to-tr from-rose-500 to-pink-500 text-white shadow-lg shadow-rose-500/25 flex items-center justify-center">
              <Zap class="w-4 h-4" />
            </div>
            <div>
              <h3 class="font-bold text-slate-900 text-base">ปัจจัยกระตุ้นต่อการก่อเหตุ (ข้อ 5)</h3>
              <p class="text-xs text-slate-500">ปัจจัยที่เกี่ยวข้อง (หนึ่งเหตุการณ์เลือกได้มากกว่า 1 ปัจจัย)</p>
            </div>
          </div>
        </div>

        <div class="mt-4 space-y-3">
          <div v-for="item in triggerFactors" :key="item.key" class="space-y-1">
            <div class="flex items-center justify-between text-xs">
              <span class="font-semibold text-slate-700">{{ item.label }}</span>
              <span class="font-bold text-slate-900">
                {{ item.count }} <span class="text-slate-400 font-normal">เหตุ ({{ item.percentage }}%)</span>
              </span>
            </div>
            <div class="w-full h-2 bg-slate-100 rounded-full overflow-hidden">
              <div
                class="h-full bg-gradient-to-r from-rose-500 to-amber-500 rounded-full transition-all duration-500"
                :style="{ width: `${maxTrigger ? (item.count / maxTrigger) * 100 : 0}%` }"
              ></div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Row 2: Section 6 (5 Warning Signs) + Section 10 & 11 (Assistance & Agencies) -->
    <div class="grid grid-cols-1 lg:grid-cols-12 gap-6">
      <!-- Section 6: 5 สัญญาณเตือน -->
      <div class="lg:col-span-5 glass-card p-6">
        <div class="flex items-center gap-2.5 pb-4 border-b border-slate-100/80">
          <div class="w-9 h-9 rounded-xl bg-gradient-to-tr from-amber-500 to-orange-500 text-white shadow-lg shadow-amber-500/25 flex items-center justify-center">
            <BellRing class="w-4 h-4" />
          </div>
          <div>
            <h3 class="font-bold text-slate-900 text-base">5 สัญญาณเตือน (ข้อ 6)</h3>
            <p class="text-xs text-slate-500">พฤติกรรมสัญญาณเตือนก่อนก่อเหตุ</p>
          </div>
        </div>

        <div class="mt-4 grid grid-cols-2 gap-3">
          <div
            v-for="item in warningSigns"
            :key="item.key"
            class="p-3.5 rounded-xl border transition-all"
            :class="item.key === 'none' ? 'bg-slate-50 border-slate-200' : 'bg-amber-50/50 border-amber-200/70'"
          >
            <div class="text-xs font-bold text-slate-700">{{ item.label }}</div>
            <div class="mt-1.5 flex items-baseline justify-between">
              <span class="text-2xl font-black" :class="item.key === 'none' ? 'text-slate-600' : 'text-amber-700'">
                {{ item.count }}
              </span>
              <span class="text-[11px] font-bold text-slate-500">{{ item.percentage }}%</span>
            </div>
          </div>
        </div>
      </div>

      <!-- Section 10 & 11: การช่วยเหลือผู้ได้รับผลกระทบ + หน่วยงานประสานงาน -->
      <div class="lg:col-span-7 glass-card p-6 grid grid-cols-1 md:grid-cols-2 gap-6">
        <!-- Section 10 -->
        <div>
          <div class="flex items-center gap-2.5 pb-3 border-b border-slate-100/80">
            <div class="w-8 h-8 rounded-xl bg-gradient-to-tr from-emerald-500 to-teal-400 text-white shadow-lg shadow-teal-500/25 flex items-center justify-center">
              <HeartHandshake class="w-4 h-4" />
            </div>
            <div>
              <h3 class="font-bold text-slate-900 text-sm">การช่วยเหลือผู้ได้รับผลกระทบ (ข้อ 10)</h3>
              <p class="text-[11px] text-slate-500">การดูแลด้านจิตใจที่ดำเนินการแล้ว</p>
            </div>
          </div>

          <div class="mt-3 space-y-2.5">
            <div v-for="item in affectedAssists" :key="item.key" class="flex items-center justify-between text-xs p-2 rounded-lg bg-slate-50 border border-slate-100">
              <span class="font-semibold text-slate-700">{{ item.label }}</span>
              <span class="font-black text-emerald-700 px-2 py-0.5 rounded-full bg-emerald-50 border border-emerald-200">
                {{ item.count }} เหตุ
              </span>
            </div>
          </div>
        </div>

        <!-- Section 11 -->
        <div>
          <div class="flex items-center gap-2.5 pb-3 border-b border-slate-100/80">
            <div class="w-8 h-8 rounded-xl bg-gradient-to-tr from-sky-500 to-blue-600 text-white shadow-lg shadow-sky-500/25 flex items-center justify-center">
              <Network class="w-4 h-4" />
            </div>
            <div>
              <h3 class="font-bold text-slate-900 text-sm">หน่วยงานที่ร่วมดำเนินการ (ข้อ 11)</h3>
              <p class="text-[11px] text-slate-500">การบูรณาการทีมและเครือข่าย</p>
            </div>
          </div>

          <div class="mt-3 space-y-2.5">
            <div v-for="item in coordinatingAgencies" :key="item.key" class="flex items-center justify-between text-xs p-2 rounded-lg bg-slate-50 border border-slate-100">
              <span class="font-semibold text-slate-700">{{ item.label }}</span>
              <span class="font-black text-sky-700 px-2 py-0.5 rounded-full bg-sky-50 border border-sky-200">
                {{ item.count }} เหตุ
              </span>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { Brain, Zap, BellRing, HeartHandshake, Network, Users, BarChart3 } from 'lucide-vue-next'

const props = defineProps({
  genderData: { type: Array, default: () => [] },
  ageGroupData: { type: Array, default: () => [] },
  perpHistory: { type: Array, default: () => [] },
  triggerFactors: { type: Array, default: () => [] },
  warningSigns: { type: Array, default: () => [] },
  affectedAssists: { type: Array, default: () => [] },
  coordinatingAgencies: { type: Array, default: () => [] }
})

const maxAge = computed(() => {
  if (!props.ageGroupData?.length) return 1
  return Math.max(...props.ageGroupData.map(x => x.count || 0), 1)
})

const maxTrigger = computed(() => {
  if (!props.triggerFactors?.length) return 1
  return Math.max(...props.triggerFactors.map(x => x.count || 0), 1)
})

const historyBarColor = (key) => {
  if (key === 'psych_only') return 'bg-purple-600'
  if (key === 'psych_and_substance') return 'bg-rose-600'
  if (key === 'substance_only') return 'bg-amber-500'
  if (key === 'new_substance_user') return 'bg-orange-400'
  if (key === 'no_history') return 'bg-emerald-500'
  if (key === 'insufficient_info') return 'bg-slate-400'
  return 'bg-slate-300'
}
</script>
