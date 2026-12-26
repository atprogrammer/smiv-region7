<template>
  <div class="relative w-full" ref="containerRef">
    <!-- Display Input -->
    <div class="relative flex items-center">
      <input
        type="text"
        readonly
        :value="displayValue"
        :placeholder="placeholder || 'วว/ดด/ปปปป (พ.ศ.)'"
        :required="required"
        :disabled="disabled"
        @click="!disabled && toggleCalendar()"
        class="w-full px-3.5 py-2 pr-10 border rounded-lg text-sm select-none font-medium transition-colors"
        :class="disabled
          ? 'bg-slate-100 border-slate-200 text-slate-500 cursor-not-allowed'
          : 'bg-white border-slate-300 text-slate-800 cursor-pointer focus:ring-2 focus:ring-sky-500 focus:border-sky-500'"
      />
      <button
        v-if="!disabled"
        type="button"
        @click="toggleCalendar"
        class="absolute right-2.5 p-1 text-slate-400 hover:text-sky-600 transition-colors focus:outline-none"
        title="เปิดปฏิทินไทย"
      >
        <Calendar class="w-4 h-4" />
      </button>
    </div>

    <!-- Hidden native input to support HTML5 form required validation -->
    <input
      type="text"
      tabindex="-1"
      aria-hidden="true"
      :value="modelValue"
      :required="required"
      class="opacity-0 absolute pointer-events-none w-0 h-0"
    />

    <!-- Thai Buddhist Calendar Popup -->
    <div
      v-if="isOpen"
      class="absolute z-50 mt-1.5 w-72 bg-white rounded-2xl border border-slate-200 shadow-xl p-3.5 font-sarabun text-slate-800 animate-in fade-in zoom-in-95 duration-150"
    >
      <!-- Calendar Header: Month/Year navigation in พ.ศ. -->
      <div class="flex items-center justify-between pb-3 border-b border-slate-100">
        <!-- Month and Year selectors -->
        <div class="flex items-center gap-1.5">
          <!-- Month Dropdown -->
          <select
            v-model="viewMonth"
            class="text-xs font-bold text-slate-800 bg-slate-50 border border-slate-200 rounded-lg px-2 py-1 focus:outline-none focus:ring-1 focus:ring-sky-500 cursor-pointer"
          >
            <option v-for="(mName, idx) in THAI_MONTHS_FULL" :key="idx" :value="idx">
              {{ mName }}
            </option>
          </select>

          <!-- Year Dropdown (พ.ศ.) -->
          <select
            v-model="viewYearCE"
            class="text-xs font-bold text-slate-800 bg-slate-50 border border-slate-200 rounded-lg px-2 py-1 focus:outline-none focus:ring-1 focus:ring-sky-500 cursor-pointer"
          >
            <option v-for="yr in yearRange" :key="yr.ce" :value="yr.ce">
              {{ yr.be }}
            </option>
          </select>
        </div>

        <!-- Month Navigation Arrows -->
        <div class="flex items-center gap-1">
          <button
            type="button"
            @click="prevMonth"
            class="p-1 rounded-lg text-slate-500 hover:text-slate-900 hover:bg-slate-100 transition-colors"
            title="เดือนก่อนหน้า"
          >
            <ChevronLeft class="w-4 h-4" />
          </button>
          <button
            type="button"
            @click="nextMonth"
            class="p-1 rounded-lg text-slate-500 hover:text-slate-900 hover:bg-slate-100 transition-colors"
            title="เดือนถัดไป"
          >
            <ChevronRight class="w-4 h-4" />
          </button>
        </div>
      </div>

      <!-- Days of Week Header (Thai) -->
      <div class="grid grid-cols-7 gap-1 text-center py-2 text-xs font-bold border-b border-slate-100">
        <span class="text-rose-500">อา.</span>
        <span class="text-slate-600">จ.</span>
        <span class="text-slate-600">อ.</span>
        <span class="text-slate-600">พ.</span>
        <span class="text-slate-600">พฤ.</span>
        <span class="text-slate-600">ศ.</span>
        <span class="text-indigo-500">ส.</span>
      </div>

      <!-- Calendar Days Grid -->
      <div class="grid grid-cols-7 gap-1 text-center pt-2 text-xs">
        <!-- Blank days from previous month -->
        <div
          v-for="blank in startDayOfWeek"
          :key="'prev-' + blank"
          class="h-8 flex items-center justify-center text-slate-300 select-none text-[11px]"
        >
          {{ prevMonthDays - startDayOfWeek + blank }}
        </div>

        <!-- Current month days -->
        <button
          v-for="day in daysInCurrentMonth"
          :key="'day-' + day"
          type="button"
          @click="selectDate(day)"
          class="h-8 rounded-lg flex items-center justify-center font-medium transition-all relative"
          :class="[
            isSelected(day)
              ? 'bg-sky-600 text-white font-black shadow-sm scale-105'
              : isToday(day)
              ? 'bg-sky-50 text-sky-700 font-bold ring-1 ring-sky-300'
              : 'text-slate-700 hover:bg-slate-100 hover:text-slate-900'
          ]"
        >
          <span>{{ day }}</span>
          <span
            v-if="isToday(day) && !isSelected(day)"
            class="absolute bottom-1 w-1 h-1 rounded-full bg-sky-600"
          ></span>
        </button>
      </div>

      <!-- Calendar Footer: Quick Actions in Thai -->
      <div class="mt-3 pt-2.5 border-t border-slate-100 flex items-center justify-between text-xs font-semibold">
        <button
          type="button"
          @click="clearDate"
          class="px-2.5 py-1 text-slate-500 hover:text-rose-600 hover:bg-rose-50 rounded-lg transition-colors"
        >
          ล้างค่า
        </button>
        <button
          type="button"
          @click="selectToday"
          class="px-3 py-1 bg-sky-50 text-sky-700 hover:bg-sky-100 rounded-lg transition-colors font-bold"
        >
          วันนี้
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted, watch } from 'vue'
import { Calendar, ChevronLeft, ChevronRight } from 'lucide-vue-next'

const THAI_MONTHS_FULL = [
  'มกราคม', 'กุมภาพันธ์', 'มีนาคม', 'เมษายน',
  'พฤษภาคม', 'มิถุนายน', 'กรกฎาคม', 'สิงหาคม',
  'กันยายน', 'ตุลาคม', 'พฤศจิกายน', 'ธันวาคม'
]

const THAI_MONTHS_SHORT = [
  'ม.ค.', 'ก.พ.', 'มี.ค.', 'เม.ย.',
  'พ.ค.', 'มิ.ย.', 'ก.ค.', 'ส.ค.',
  'ก.ย.', 'ต.ค.', 'พ.ย.', 'ธ.ค.'
]

const props = defineProps({
  modelValue: {
    type: String, // Expects 'YYYY-MM-DD'
    default: ''
  },
  placeholder: {
    type: String,
    default: ''
  },
  required: {
    type: Boolean,
    default: false
  },
  disabled: {
    type: Boolean,
    default: false
  }
})

const emit = defineEmits(['update:modelValue'])

const containerRef = ref(null)
const isOpen = ref(false)

// Compute current date in Thailand (Asia/Bangkok) timezone
const getBangkokToday = () => {
  const formatter = new Intl.DateTimeFormat('en-CA', {
    timeZone: 'Asia/Bangkok',
    year: 'numeric',
    month: '2-digit',
    day: '2-digit'
  })
  const [y, m, d] = formatter.format(new Date()).split('-').map(Number)
  return { year: y, month: m - 1, day: d }
}

const bangkokNow = getBangkokToday()
const currentCEYear = bangkokNow.year
const currentMonth = bangkokNow.month
const currentDay = bangkokNow.day

// Calendar navigation state (CE year and month 0-11)
const viewYearCE = ref(currentCEYear)
const viewMonth = ref(currentMonth)

// Synchronize view with modelValue on change
const syncFromModelValue = (val) => {
  if (val && /^\d{4}-\d{2}-\d{2}$/.test(val)) {
    const parts = val.split('-')
    const y = parseInt(parts[0], 10)
    const m = parseInt(parts[1], 10) - 1
    if (!isNaN(y) && !isNaN(m)) {
      viewYearCE.value = y
      viewMonth.value = m
    }
  }
}

watch(() => props.modelValue, (newVal) => {
  syncFromModelValue(newVal)
}, { immediate: true })

// Range of Buddhist Era years: from 10 years past to 5 years future
const yearRange = computed(() => {
  const years = []
  const baseYear = currentCEYear
  for (let y = baseYear - 15; y <= baseYear + 5; y++) {
    years.push({
      ce: y,
      be: y + 543
    })
  }
  return years
})

// Number of days in view month
const daysInCurrentMonth = computed(() => {
  return new Date(viewYearCE.value, viewMonth.value + 1, 0).getDate()
})

// Number of days in previous month
const prevMonthDays = computed(() => {
  return new Date(viewYearCE.value, viewMonth.value, 0).getDate()
})

// Day of week for 1st day of month (0 = Sunday, 6 = Saturday)
const startDayOfWeek = computed(() => {
  return new Date(viewYearCE.value, viewMonth.value, 1).getDay()
})

// Formatted Display Value (Thai Buddhist Era format: วันที่ เดือน พ.ศ.)
const displayValue = computed(() => {
  if (!props.modelValue || !/^\d{4}-\d{2}-\d{2}$/.test(props.modelValue)) {
    return ''
  }
  const parts = props.modelValue.split('-')
  const y = parseInt(parts[0], 10)
  const m = parseInt(parts[1], 10) - 1
  const d = parseInt(parts[2], 10)
  const beYear = y + 543
  const dd = String(d).padStart(2, '0')
  const mm = String(m + 1).padStart(2, '0')
  return `${dd}/${mm}/${beYear}`
})

const isSelected = (day) => {
  if (!props.modelValue) return false
  const parts = props.modelValue.split('-')
  const y = parseInt(parts[0], 10)
  const m = parseInt(parts[1], 10) - 1
  const d = parseInt(parts[2], 10)
  return y === viewYearCE.value && m === viewMonth.value && d === day
}

const isToday = (day) => {
  const now = getBangkokToday()
  return (
    now.year === viewYearCE.value &&
    now.month === viewMonth.value &&
    now.day === day
  )
}

const toggleCalendar = () => {
  if (props.disabled) return
  isOpen.value = !isOpen.value
}

const prevMonth = () => {
  if (viewMonth.value === 0) {
    viewMonth.value = 11
    viewYearCE.value--
  } else {
    viewMonth.value--
  }
}

const nextMonth = () => {
  if (viewMonth.value === 11) {
    viewMonth.value = 0
    viewYearCE.value++
  } else {
    viewMonth.value++
  }
}

const selectDate = (day) => {
  const mm = String(viewMonth.value + 1).padStart(2, '0')
  const dd = String(day).padStart(2, '0')
  const isoDate = `${viewYearCE.value}-${mm}-${dd}`
  emit('update:modelValue', isoDate)
  isOpen.value = false
}

const selectToday = () => {
  const now = getBangkokToday()
  viewYearCE.value = now.year
  viewMonth.value = now.month
  selectDate(now.day)
}

const clearDate = () => {
  emit('update:modelValue', '')
  isOpen.value = false
}

// Click outside to close calendar
const handleClickOutside = (e) => {
  if (containerRef.value && !containerRef.value.contains(e.target)) {
    isOpen.value = false
  }
}

onMounted(() => {
  if (typeof document !== 'undefined') {
    document.addEventListener('click', handleClickOutside)
  }
})

onUnmounted(() => {
  if (typeof document !== 'undefined') {
    document.removeEventListener('click', handleClickOutside)
  }
})
</script>
