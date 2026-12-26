<template>
  <div class="glass-card p-6 overflow-hidden">
    <div class="flex flex-col sm:flex-row sm:items-center justify-between -mx-6 -mt-6 px-6 pt-5 pb-4 bg-gradient-to-r from-blue-50/70 via-white/60 to-cyan-50/50 border-b border-blue-100/70 gap-3">
      <!-- Title -->
      <div class="flex items-center gap-2.5">
        <div class="w-9 h-9 rounded-xl bg-gradient-to-tr from-blue-600 to-cyan-500 text-white shadow-lg shadow-blue-500/25 flex items-center justify-center">
          <TrendingUp class="w-4 h-4" />
        </div>
        <div>
          <h3 class="font-bold text-slate-900 text-base sm:text-lg">
            {{ compareMode === 'compare' ? 'เปรียบเทียบแนวโน้มการเกิดเหตุรายเดือน (แยกปีงบประมาณ)' : `แนวโน้มการเกิดเหตุรายเดือน ปีงบประมาณ ${fiscalYear}` }}
          </h3>
          <p class="text-xs text-slate-500">สถิติการเกิดเหตุการณ์จำแนกรายเดือนตามปีงบประมาณ (ต.ค. - ก.ย.) &bull; คลิกชื่อปีบนกราฟเพื่อเปิด/ปิดเส้น</p>
        </div>
      </div>

      <!-- Controls: Compare Toggle, Toggle Line/Bar & Stats Badges -->
      <div class="flex flex-wrap items-center gap-2.5">
        <!-- Quick Insight Badges -->
        <div v-if="compareMode === 'single' && peakMonth" class="hidden md:flex items-center gap-2 text-xs">
          <span class="px-2.5 py-1 rounded-xl bg-rose-50 text-rose-700 font-bold border border-rose-100 flex items-center gap-1">
            <Flame class="w-3.5 h-3.5 text-rose-500" />
            <span>สูงสุด: {{ peakMonth.month_name }} ({{ peakMonth.count }} เคส)</span>
          </span>
          <span class="px-2.5 py-1 rounded-xl bg-slate-100 text-slate-700 font-semibold border border-slate-200/60">
            เฉลี่ย: {{ averagePerMonth }} เคส/เดือน
          </span>
        </div>
        <div v-else-if="compareMode === 'compare' && multiYearData.length" class="hidden xl:flex items-center gap-1.5 text-[11px]">
          <span
            v-for="(yr, idx) in multiYearData"
            :key="yr.fiscal_year"
            class="px-2 py-1 rounded-lg font-bold border bg-slate-50 text-slate-700 border-slate-200"
          >
            {{ yr.fiscal_year }}: <strong :style="{ color: YEAR_COLORS[idx % YEAR_COLORS.length].border }">{{ yr.total }}</strong>
          </span>
        </div>

        <!-- Mode Toggle: Single Year vs Multi-Year Comparison -->
        <div v-if="multiYearData && multiYearData.length > 1" class="flex p-1 bg-indigo-50 rounded-xl border border-indigo-200/80 text-xs font-semibold">
          <button
            type="button"
            @click="compareMode = 'single'"
            class="px-2.5 py-1.5 rounded-lg transition-all"
            :class="compareMode === 'single' ? 'bg-white text-indigo-700 shadow-sm font-bold' : 'text-indigo-700/70 hover:text-indigo-900'"
          >
            ปี {{ fiscalYear }}
          </button>
          <button
            type="button"
            @click="compareMode = 'compare'"
            class="px-2.5 py-1.5 rounded-lg transition-all"
            :class="compareMode === 'compare' ? 'bg-indigo-600 text-white shadow-sm font-bold' : 'text-indigo-700/70 hover:text-indigo-900'"
          >
            เทียบทุกปี ({{ yearRangeLabel }})
          </button>
        </div>

        <!-- Toggle Chart Type -->
        <div class="flex p-1 bg-slate-100 rounded-xl border border-slate-200/80 text-xs font-semibold">
          <button
            type="button"
            @click="chartType = 'line'"
            class="px-3 py-1.5 rounded-lg transition-all"
            :class="chartType === 'line' ? 'bg-white text-indigo-700 shadow-sm font-bold' : 'text-slate-600 hover:text-slate-900'"
          >
            กราฟเส้น (Trend)
          </button>
          <button
            type="button"
            @click="chartType = 'bar'"
            class="px-3 py-1.5 rounded-lg transition-all"
            :class="chartType === 'bar' ? 'bg-white text-indigo-700 shadow-sm font-bold' : 'text-slate-600 hover:text-slate-900'"
          >
            กราฟแท่ง (Bars)
          </button>
        </div>
      </div>
    </div>

    <!-- Chart container -->
    <div class="mt-6 w-full h-[320px] relative">
      <Line
        v-if="chartType === 'line' && chartData.labels && chartData.labels.length"
        :data="chartData"
        :options="chartOptions"
      />
      <Bar
        v-else-if="chartType === 'bar' && barChartData.labels && barChartData.labels.length"
        :data="barChartData"
        :options="barChartOptions"
      />
      <div v-else class="h-full flex items-center justify-center text-slate-400 text-sm">
        กำลังโหลดข้อมูลกราฟ...
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { TrendingUp, Flame } from 'lucide-vue-next'
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  BarElement,
  Title,
  Tooltip,
  Legend,
  Filler
} from 'chart.js'
import { Line, Bar } from 'vue-chartjs'

// Register ChartJS modules
ChartJS.register(
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  BarElement,
  Title,
  Tooltip,
  Legend,
  Filler
)

const props = defineProps({
  trendData: {
    type: Array,
    required: true,
    default: () => []
  },
  multiYearData: {
    type: Array,
    default: () => []
  },
  fiscalYear: {
    type: [Number, String],
    default: 2569
  }
})

const chartType = ref('line')
const compareMode = ref('single')

const FISCAL_MONTH_LABELS = ['ต.ค.', 'พ.ย.', 'ธ.ค.', 'ม.ค.', 'ก.พ.', 'มี.ค.', 'เม.ย.', 'พ.ค.', 'มิ.ย.', 'ก.ค.', 'ส.ค.', 'ก.ย.']
const YEAR_COLORS = [
  { border: '#0ea5e9', bg: 'rgba(14, 165, 233, 0.14)' }, // 2566 Sky Cyan
  { border: '#14b8a6', bg: 'rgba(20, 184, 166, 0.14)' }, // 2567 Mint Teal
  { border: '#f59e0b', bg: 'rgba(245, 158, 11, 0.14)' }, // 2568 Apricot Amber
  { border: '#6366f1', bg: 'rgba(99, 102, 241, 0.14)' }, // 2569 Electric Indigo
  { border: '#ec4899', bg: 'rgba(236, 72, 153, 0.14)' }  // 2570 Vivid Pink
]

const yearRangeLabel = computed(() => {
  if (!props.multiYearData?.length) return ''
  const yrs = props.multiYearData.map(x => String(x.fiscal_year).slice(-2))
  return yrs.length > 1 ? `${yrs[0]}–${yrs[yrs.length - 1]}` : yrs[0]
})

// Statistical calculations
const peakMonth = computed(() => {
  if (!props.trendData || !props.trendData.length) return null
  return [...props.trendData].sort((a, b) => b.count - a.count)[0]
})

const averagePerMonth = computed(() => {
  if (!props.trendData || !props.trendData.length) return 0
  const total = props.trendData.reduce((s, x) => s + x.count, 0)
  return (total / props.trendData.length).toFixed(1)
})

// Custom plugin to draw numbers directly above data points (single-year mode only to avoid clutter)
const dataLabelPlugin = {
  id: 'customDataLabels',
  afterDatasetsDraw(chart) {
    if (chart.data.datasets.length > 1) return
    const { ctx } = chart
    chart.data.datasets.forEach((dataset, datasetIndex) => {
      const meta = chart.getDatasetMeta(datasetIndex)
      if (!meta.hidden) {
        meta.data.forEach((element, index) => {
          const value = dataset.data[index]
          if (value !== undefined && value !== null) {
            ctx.save()
            ctx.fillStyle = '#0284c7' // Sky 600
            ctx.font = 'bold 12px Sarabun, sans-serif'
            ctx.textAlign = 'center'
            ctx.textBaseline = 'bottom'
            ctx.fillText(value, element.x, element.y - 8)
            ctx.restore()
          }
        })
      }
    })
  }
}

ChartJS.register(dataLabelPlugin)

const chartData = computed(() => {
  if (compareMode.value === 'compare' && props.multiYearData?.length) {
    return {
      labels: FISCAL_MONTH_LABELS,
      datasets: props.multiYearData.map((yr, idx) => {
        const pal = YEAR_COLORS[idx % YEAR_COLORS.length]
        return {
          label: `ปีงบ ${yr.fiscal_year} (${yr.total} เคส)`,
          data: yr.counts,
          borderColor: pal.border,
          backgroundColor: pal.bg,
          borderWidth: 2.5,
          pointBackgroundColor: pal.border,
          pointBorderColor: '#ffffff',
          pointBorderWidth: 2,
          pointRadius: 4.5,
          pointHoverRadius: 7,
          tension: 0.25,
          fill: false
        }
      })
    }
  }

  const labels = props.trendData.map(item => `${item.month_name} ${item.year - 543}`)
  const counts = props.trendData.map(item => item.count)

  return {
    labels,
    datasets: [
      {
        label: `จำนวนเคสรายเดือน ปีงบประมาณ ${props.fiscalYear}`,
        data: counts,
        borderColor: '#2563eb', // Electric Blue-600
        backgroundColor: 'rgba(14, 165, 233, 0.16)',
        borderWidth: 3,
        pointBackgroundColor: '#2563eb',
        pointBorderColor: '#ffffff',
        pointBorderWidth: 2.5,
        pointRadius: 6,
        pointHoverRadius: 8,
        pointHoverBackgroundColor: '#312e81',
        pointHoverBorderColor: '#ffffff',
        tension: 0.25,
        fill: true
      }
    ]
  }
})

const barChartData = computed(() => {
  if (compareMode.value === 'compare' && props.multiYearData?.length) {
    return {
      labels: FISCAL_MONTH_LABELS,
      datasets: props.multiYearData.map((yr, idx) => {
        const pal = YEAR_COLORS[idx % YEAR_COLORS.length]
        return {
          label: `ปีงบ ${yr.fiscal_year} (${yr.total} เคส)`,
          data: yr.counts,
          backgroundColor: pal.border,
          borderRadius: 4,
          borderSkipped: false
        }
      })
    }
  }

  const labels = props.trendData.map(item => `${item.month_name} ${item.year - 543}`)
  const counts = props.trendData.map(item => item.count)

  return {
    labels,
    datasets: [
      {
        label: `จำนวนเคสรายเดือน ปีงบประมาณ ${props.fiscalYear}`,
        data: counts,
        backgroundColor: '#4f46e5',
        borderRadius: 8,
        borderSkipped: false
      }
    ]
  }
})

const chartOptions = {
  responsive: true,
  maintainAspectRatio: false,
  plugins: {
    legend: {
      display: true,
      position: 'top',
      align: 'start',
      labels: {
        font: { family: 'Sarabun, sans-serif', size: 13, weight: '600' },
        color: '#1e293b',
        boxWidth: 12,
        boxHeight: 12,
        usePointStyle: true,
        pointStyle: 'circle'
      }
    },
    tooltip: {
      backgroundColor: '#0f172a',
      titleFont: { family: 'Sarabun, sans-serif', size: 14, weight: 'bold' },
      bodyFont: { family: 'Sarabun, sans-serif', size: 13 },
      padding: 10,
      cornerRadius: 8,
      callbacks: {
        label: function (context) {
          return ` ${context.dataset.label}: ${context.parsed.y} เหตุการณ์`
        }
      }
    }
  },
  scales: {
    y: {
      beginAtZero: true,
      suggestedMax: 8,
      ticks: {
        stepSize: 2,
        font: { family: 'Sarabun, sans-serif', size: 12 },
        color: '#64748b'
      },
      grid: {
        color: '#f1f5f9'
      },
      border: { dash: [4, 4] }
    },
    x: {
      ticks: {
        font: { family: 'Sarabun, sans-serif', size: 12 },
        color: '#475569'
      },
      grid: {
        display: false
      }
    }
  }
}

const barChartOptions = {
  responsive: true,
  maintainAspectRatio: false,
  plugins: {
    legend: {
      display: true,
      position: 'top',
      align: 'start',
      labels: {
        font: { family: 'Sarabun, sans-serif', size: 13, weight: '600' },
        color: '#1e293b',
        boxWidth: 12,
        boxHeight: 12,
        usePointStyle: true,
        pointStyle: 'rectRounded'
      }
    },
    tooltip: {
      backgroundColor: '#0f172a',
      titleFont: { family: 'Sarabun, sans-serif', size: 14, weight: 'bold' },
      bodyFont: { family: 'Sarabun, sans-serif', size: 13 },
      padding: 10,
      cornerRadius: 8,
      callbacks: {
        label: function (context) {
          return ` ${context.dataset.label}: ${context.parsed.y} เหตุการณ์`
        }
      }
    }
  },
  scales: {
    y: {
      beginAtZero: true,
      suggestedMax: 8,
      ticks: {
        stepSize: 2,
        font: { family: 'Sarabun, sans-serif', size: 12 },
        color: '#64748b'
      },
      grid: {
        color: '#f1f5f9'
      }
    },
    x: {
      ticks: {
        font: { family: 'Sarabun, sans-serif', size: 12 },
        color: '#475569'
      },
      grid: {
        display: false
      }
    }
  }
}
</script>
