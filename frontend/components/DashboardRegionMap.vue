<template>
  <div class="glass-card overflow-hidden">
    <!-- Header with Controls -->
    <div class="p-5 bg-gradient-to-r from-sky-50/75 via-white/60 to-blue-50/50 border-b border-sky-100/70 flex flex-col md:flex-row md:items-center justify-between gap-4">
      <div>
        <div class="flex items-center gap-2.5">
          <div class="w-9 h-9 rounded-xl bg-gradient-to-tr from-sky-500 to-blue-600 text-white shadow-lg shadow-sky-500/25 flex items-center justify-center">
            <Map class="w-4 h-4" />
          </div>
          <div>
            <h3 class="font-bold text-slate-800 text-base flex items-center gap-2">
              <span>แผนที่สถานการณ์เชิงพื้นที่ เขตสุขภาพที่ 7</span>
              <span class="text-xs font-semibold px-2 py-0.5 rounded-full bg-sky-100 text-sky-700">
                ร้อยแก่นสารสินธุ์ (4 จังหวัด)
              </span>
            </h3>
            <p class="text-xs text-slate-500 mt-0.5">
              คลิกที่จังหวัดเพื่อกรองข้อมูลทั้งแดชบอร์ด &bull; เลื่อนเมาส์เพื่อดูสถิติรายพื้นที่
            </p>
          </div>
        </div>
      </div>

      <!-- Metric Switcher & Reset -->
      <div class="flex flex-wrap items-center gap-2">
        <div class="inline-flex rounded-xl bg-slate-100 p-1 text-xs font-semibold text-slate-600">
          <button
            type="button"
            @click="activeMetric = 'incidents'"
            class="px-3 py-1.5 rounded-lg transition-all"
            :class="activeMetric === 'incidents' ? 'bg-white text-indigo-700 shadow-sm font-bold' : 'hover:text-slate-900'"
          >
            จำนวนเหตุการณ์
          </button>
          <button
            type="button"
            @click="activeMetric = 'deaths'"
            class="px-3 py-1.5 rounded-lg transition-all"
            :class="activeMetric === 'deaths' ? 'bg-white text-rose-700 shadow-sm font-bold' : 'hover:text-slate-900'"
          >
            ผู้เสียชีวิต
          </button>
          <button
            type="button"
            @click="activeMetric = 'injured'"
            class="px-3 py-1.5 rounded-lg transition-all"
            :class="activeMetric === 'injured' ? 'bg-white text-amber-700 shadow-sm font-bold' : 'hover:text-slate-900'"
          >
            ผู้บาดเจ็บ
          </button>
        </div>

        <button
          v-if="selectedProvince"
          type="button"
          @click="clearProvinceSelection"
          class="px-3 py-1.5 rounded-xl border border-sky-200 bg-sky-50 text-sky-700 text-xs font-semibold hover:bg-sky-100 flex items-center gap-1 transition-colors"
        >
          <RotateCcw class="w-3.5 h-3.5" />
          <span>แสดงทั้ง 4 จังหวัด (ล้างตัวกรอง)</span>
        </button>
      </div>
    </div>

    <!-- Map Container -->
    <div class="relative w-full h-[480px] bg-[#f4f5f7] overflow-hidden">
      <!-- Leaflet Target Div -->
      <div ref="mapContainer" class="region-map-canvas w-full h-full min-h-[480px] z-0"></div>

      <!-- Loading State Overlay -->
      <div v-if="isLoading" class="absolute inset-0 z-[500] bg-white/80 backdrop-blur-sm flex flex-col items-center justify-center gap-2">
        <div class="animate-spin w-8 h-8 border-4 border-sky-600 border-t-transparent rounded-full"></div>
        <span class="text-xs font-semibold text-slate-600">กำลังโหลดแผนที่เขตสุขภาพที่ 7...</span>
      </div>

      <!-- Error State Overlay -->
      <div v-if="mapError" class="absolute inset-0 z-[500] bg-white/95 flex flex-col items-center justify-center p-6 text-center">
        <div class="w-10 h-10 rounded-full bg-rose-100 text-rose-600 flex items-center justify-center mb-2">!</div>
        <p class="text-sm font-bold text-slate-800">{{ mapError }}</p>
        <button @click="initMap" class="mt-3 px-3 py-1.5 bg-sky-600 text-white rounded-lg text-xs font-bold hover:bg-sky-700">
          ลองใหม่อีกครั้ง
        </button>
      </div>

      <!-- Floating Map Info Badge (Bottom Left) -->
      <div class="absolute bottom-4 left-4 z-[400] bg-white/95 backdrop-blur-sm p-3.5 rounded-xl border border-slate-200 shadow-md text-xs space-y-2 max-w-xs">
        <div class="font-bold text-slate-800 flex items-center justify-between border-b pb-1.5">
          <span>ความหนาแน่น: {{ metricLabel }}</span>
          <span v-if="hoveredProvince" class="text-sky-600 font-black">
            {{ hoveredProvince.name_th }}
          </span>
        </div>

        <!-- Dynamic Legend Scale matching active metric -->
        <div class="flex items-center gap-1 text-[11px] text-slate-600">
          <span>น้อย</span>
          <div class="flex h-2.5 flex-1 rounded-full overflow-hidden mx-1.5 shadow-inner">
            <template v-if="activeMetric === 'deaths'">
              <div class="flex-1 bg-[#fecdd3]"></div>
              <div class="flex-1 bg-[#fb7185]"></div>
              <div class="flex-1 bg-[#e11d48]"></div>
              <div class="flex-1 bg-[#9f1239]"></div>
            </template>
            <template v-else-if="activeMetric === 'injured'">
              <div class="flex-1 bg-[#fde68a]"></div>
              <div class="flex-1 bg-[#fbbf24]"></div>
              <div class="flex-1 bg-[#f97316]"></div>
              <div class="flex-1 bg-[#c2410c]"></div>
            </template>
            <template v-else>
              <div class="flex-1 bg-[#7dd3fc]"></div>
              <div class="flex-1 bg-[#0284c7]"></div>
              <div class="flex-1 bg-[#4f46e5]"></div>
              <div class="flex-1 bg-[#312e81]"></div>
            </template>
          </div>
          <span>มาก</span>
        </div>

        <div v-if="hoveredProvince" class="pt-1 border-t text-[11px] text-slate-700 space-y-0.5">
          <div class="flex justify-between">
            <span>เหตุการณ์:</span>
            <span class="font-bold">{{ hoveredProvince.incident_count }} เหตุ</span>
          </div>
          <div class="flex justify-between text-rose-600">
            <span>เสียชีวิต:</span>
            <span class="font-bold">{{ hoveredProvince.deaths }} ราย</span>
          </div>
          <div class="flex justify-between text-amber-600">
            <span>บาดเจ็บ:</span>
            <span class="font-bold">{{ hoveredProvince.injured }} ราย</span>
          </div>
        </div>
      </div>

      <!-- Quick Province Jump Pills (Top Right) -->
      <div class="absolute top-4 right-4 z-[400] hidden sm:flex flex-col gap-1.5 bg-white/95 backdrop-blur-sm p-2 rounded-xl border border-slate-200 shadow-md text-xs">
        <span class="text-[10px] font-bold text-slate-400 px-2 uppercase tracking-wider">เลือกโฟกัส</span>
        <button
          v-for="prov in REGION_7_PROVINCES"
          :key="prov"
          @click="selectProvince(prov)"
          class="px-2.5 py-1 text-left rounded-lg text-xs font-semibold transition-colors flex items-center justify-between gap-3"
          :class="selectedProvince === prov ? 'bg-sky-600 text-white shadow-sm' : 'text-slate-700 hover:bg-slate-100'"
        >
          <span>{{ prov }}</span>
          <span class="text-[10px] px-1.5 py-0.2 rounded-full font-bold" :class="selectedProvince === prov ? 'bg-sky-700 text-white' : 'bg-slate-100 text-slate-600'">
            {{ getProvinceCount(prov) }}
          </span>
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted, watch, nextTick } from 'vue'
import { Map, RotateCcw } from 'lucide-vue-next'
import { useApi } from '~/composables/useApi'

const { apiUrl } = useApi()

const REGION_7_PROVINCES = ['ขอนแก่น', 'ร้อยเอ็ด', 'มหาสารคาม', 'กาฬสินธุ์']

// Optimized centroid locations for badges (prevent label overlapping)
const PROVINCE_CENTROIDS = {
  'ขอนแก่น': [16.4322, 102.75],
  'กาฬสินธุ์': [16.55, 103.52],
  'มหาสารคาม': [16.12, 103.20],
  'ร้อยเอ็ด': [15.98, 103.75]
}

const props = defineProps({
  provinceData: {
    type: Array,
    default: () => []
  },
  selectedProvince: {
    type: String,
    default: ''
  }
})

const emit = defineEmits(['select-province'])

const mapContainer = ref(null)
const activeMetric = ref('incidents') // 'incidents' | 'deaths' | 'injured'
const hoveredProvince = ref(null)
const isLoading = ref(true)
const mapError = ref('')

let mapInstance = null
let geoJsonLayer = null
let markerLayer = null
let L = null

const metricLabel = computed(() => {
  if (activeMetric.value === 'deaths') return 'ผู้เสียชีวิต (ราย)'
  if (activeMetric.value === 'injured') return 'ผู้บาดเจ็บ (ราย)'
  return 'จำนวนเหตุการณ์ (ครั้ง)'
})

// Quick helper to get data for a province
const getProvinceStat = (provName) => {
  const match = props.provinceData.find(p => p.province === provName)
  return match || { province: provName, incident_count: 0, deaths: 0, injured: 0 }
}

const getProvinceCount = (provName) => {
  const stat = getProvinceStat(provName)
  if (activeMetric.value === 'deaths') return `${stat.deaths}`
  if (activeMetric.value === 'injured') return `${stat.injured}`
  return `${stat.incident_count}`
}

const getMetricValue = (provName) => {
  const stat = getProvinceStat(provName)
  if (activeMetric.value === 'deaths') return stat.deaths || 0
  if (activeMetric.value === 'injured') return stat.injured || 0
  return stat.incident_count || 0
}

// Color scale with ranked normalization to guarantee visual distinction
const getColor = (val, allValues) => {
  if (val === undefined || val === null || val <= 0) return '#e2e8f0'

  const sorted = [...new Set(allValues)].sort((a, b) => a - b)
  if (sorted.length <= 1) {
    return activeMetric.value === 'deaths' ? '#fb7185' : activeMetric.value === 'injured' ? '#fbbf24' : '#4f46e5'
  }

  const rank = sorted.indexOf(val)
  const ratio = rank / (sorted.length - 1)

  if (activeMetric.value === 'deaths') {
    if (ratio >= 0.8) return '#9f1239' // Deep rose
    if (ratio >= 0.5) return '#e11d48'
    if (ratio >= 0.25) return '#fb7185'
    return '#fecdd3'
  } else if (activeMetric.value === 'injured') {
    if (ratio >= 0.8) return '#c2410c' // Dark orange
    if (ratio >= 0.5) return '#f97316'
    if (ratio >= 0.25) return '#fbbf24'
    return '#fde68a'
  } else {
    // incidents
    if (ratio >= 0.8) return '#312e81' // Deep Indigo (highest)
    if (ratio >= 0.5) return '#4f46e5' // Indigo
    if (ratio >= 0.25) return '#0284c7' // Ocean Blue
    return '#7dd3fc' // Soft Sky Blue (lowest)
  }
}

const resolveLeaflet = async () => {
  if (typeof window !== 'undefined' && window.L && typeof window.L.map === 'function') {
    return window.L
  }
  const mod = await import('leaflet')
  let lib = mod.default || mod
  if (lib && lib.default && typeof lib.default.map === 'function') {
    lib = lib.default
  }
  if (typeof window !== 'undefined' && window.L && typeof window.L.map === 'function') {
    return window.L
  }
  return lib
}

const initMap = async () => {
  if (!process.client) return

  isLoading.value = true
  mapError.value = ''

  try {
    if (!mapContainer.value) {
      await nextTick()
    }
    if (!mapContainer.value) {
      console.warn('Map container DOM ref not found')
      return
    }

    L = await resolveLeaflet()

    if (!L || typeof L.map !== 'function') {
      throw new Error('Leaflet library failed to load L.map function')
    }

    if (mapInstance) {
      mapInstance.remove()
      mapInstance = null
    }

    // Initial center on Region 7 centroid
    mapInstance = L.map(mapContainer.value, {
      center: [16.25, 103.20],
      zoom: 8,
      minZoom: 7,
      maxZoom: 13,
      zoomControl: false,
      scrollWheelZoom: true
    })

    // Add zoom controls at top-left
    L.control.zoom({ position: 'topleft' }).addTo(mapInstance)

    // ESRI World Light Gray Canvas (100% Free, No Watermark, No API Key Required)
    const esriGrayUrl = 'https://server.arcgisonline.com/ArcGIS/rest/services/Canvas/World_Light_Gray_Base/MapServer/tile/{z}/{y}/{x}'
    L.tileLayer(esriGrayUrl, {
      attribution: '&copy; Esri &mdash; Esri, DeLorme, NAVTEQ',
      maxZoom: 16
    }).addTo(mapInstance)

    // Invalidate size once DOM is painted
    setTimeout(() => {
      if (mapInstance) {
        mapInstance.invalidateSize()
      }
    }, 200)

    // Load GeoJSON
    await loadGeoJson()
  } catch (err) {
    console.error('Failed to initialize Leaflet map:', err)
    mapError.value = `เกิดข้อผิดพลาดในการโหลดแผนที่: ${err.message}`
  } finally {
    isLoading.value = false
  }
}

const loadGeoJson = async () => {
  if (!mapInstance || !L) return

  try {
    let geojsonData = null

    // 1. Try static geojson
    try {
      const res = await fetch('/geojson/region7.json')
      if (res.ok) {
        geojsonData = await res.json()
      }
    } catch (e) {
      console.warn('Failed fetching /geojson/region7.json, trying API route...', e)
    }

    // 2. Fallback to API endpoint
    if (!geojsonData || !geojsonData.features) {
      const resApi = await fetch(apiUrl('/api/geojson/region7'))
      if (resApi.ok) {
        geojsonData = await resApi.json()
      }
    }

    if (!geojsonData || !geojsonData.features) {
      throw new Error('GeoJSON data is empty or invalid format')
    }

    // Collect all metric values for relative ranking
    const allValues = REGION_7_PROVINCES.map(p => getMetricValue(p))

    // Remove existing layers
    if (geoJsonLayer) mapInstance.removeLayer(geoJsonLayer)
    if (markerLayer) mapInstance.removeLayer(markerLayer)

    markerLayer = L.layerGroup().addTo(mapInstance)

    // Style function for polygons
    const styleFeature = (feature) => {
      const provName = feature.properties.name_th
      const val = getMetricValue(provName)
      const isSelected = props.selectedProvince === provName

      return {
        fillColor: getColor(val, allValues),
        weight: isSelected ? 3.5 : 2,
        opacity: 1,
        color: isSelected ? '#0f172a' : '#ffffff',
        dashArray: isSelected ? '' : '1',
        fillOpacity: isSelected ? 0.92 : 0.78
      }
    }

    // Interactive event handlers
    const onEachFeature = (feature, layer) => {
      const provName = feature.properties.name_th
      const stat = getProvinceStat(provName)

      // Hover events
      layer.on({
        mouseover: (e) => {
          const l = e.target
          l.setStyle({
            weight: 3.5,
            color: '#0f172a',
            fillOpacity: 0.95
          })
          l.bringToFront()
          hoveredProvince.value = {
            name_th: provName,
            ...stat
          }
        },
        mouseout: (e) => {
          if (geoJsonLayer) geoJsonLayer.resetStyle(e.target)
          hoveredProvince.value = null
        },
        click: () => {
          selectProvince(provName)
        }
      })

      // Add Centroid Badge Marker
      const centerCoords = PROVINCE_CENTROIDS[provName] || feature.properties.center
      if (centerCoords) {
        const [lat, lng] = centerCoords
        const val = getMetricValue(provName)
        const isSel = props.selectedProvince === provName

        const badgeDotColor = activeMetric.value === 'deaths' ? 'bg-rose-500' : activeMetric.value === 'injured' ? 'bg-amber-500' : 'bg-indigo-600'
        const badgeNumColor = activeMetric.value === 'deaths' ? 'text-rose-700' : activeMetric.value === 'injured' ? 'text-amber-700' : 'text-indigo-700'

        const customIcon = L.divIcon({
          className: 'custom-map-badge',
          html: `
            <div class="cursor-pointer transform -translate-x-1/2 -translate-y-1/2 flex items-center gap-1.5 px-3 py-1 rounded-full bg-white/95 border ${isSel ? 'border-indigo-600 ring-2 ring-indigo-300' : 'border-slate-300'} shadow-md text-xs font-bold text-slate-800 transition-all hover:scale-105">
              <span class="w-2.5 h-2.5 rounded-full ${badgeDotColor} animate-pulse"></span>
              <span>${provName}</span>
              <span class="bg-slate-100 px-1.5 py-0.5 rounded-full text-[11px] ${badgeNumColor} font-black">${val}</span>
            </div>
          `,
          iconSize: [110, 26],
          iconAnchor: [55, 13]
        })

        const marker = L.marker([lat, lng], { icon: customIcon })
        marker.on('click', () => selectProvince(provName))
        marker.addTo(markerLayer)
      }
    }

    geoJsonLayer = L.geoJSON(geojsonData, {
      style: styleFeature,
      onEachFeature
    }).addTo(mapInstance)

    // Fit bounds to Region 7
    if (geoJsonLayer.getBounds().isValid()) {
      mapInstance.fitBounds(geoJsonLayer.getBounds(), { padding: [30, 30] })
    }
  } catch (err) {
    console.error('Error loading GeoJSON:', err)
  }
}

const selectProvince = (provName) => {
  if (props.selectedProvince === provName) {
    emit('select-province', '')
  } else {
    emit('select-province', provName)
  }
}

const clearProvinceSelection = () => {
  emit('select-province', '')
}

// Watchers
watch(() => props.provinceData, () => {
  loadGeoJson()
}, { deep: true })

watch(() => props.selectedProvince, () => {
  loadGeoJson()
})

watch(() => activeMetric.value, () => {
  loadGeoJson()
})

onMounted(async () => {
  await nextTick()
  setTimeout(() => {
    initMap()
  }, 100)
})

onUnmounted(() => {
  if (mapInstance) {
    mapInstance.remove()
    mapInstance = null
  }
})
</script>

<style>
/* Leaflet container polish */
.region-map-canvas {
  width: 100% !important;
  height: 100% !important;
  min-height: 480px !important;
}
.custom-map-badge {
  background: transparent !important;
  border: none !important;
}
.leaflet-container {
  font-family: 'Sarabun', sans-serif !important;
  background-color: #f1f5f9 !important;
  width: 100% !important;
  height: 100% !important;
}
.leaflet-popup-content-wrapper {
  border-radius: 12px;
  box-shadow: 0 10px 25px -5px rgba(0, 0, 0, 0.1), 0 8px 10px -6px rgba(0, 0, 0, 0.1);
}
</style>
