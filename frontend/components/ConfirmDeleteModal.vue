<template>
  <div v-if="isOpen" class="fixed inset-0 z-50 overflow-y-auto bg-slate-900/60 backdrop-blur-sm flex items-center justify-center p-4">
    <div class="bg-white rounded-2xl max-w-md w-full p-6 shadow-2xl border border-slate-100 transform transition-all animate-in fade-in zoom-in-95 duration-150">
      <div class="flex items-center gap-4">
        <div class="w-12 h-12 rounded-full bg-rose-100 flex items-center justify-center text-rose-600 flex-shrink-0">
          <AlertTriangle class="w-6 h-6" />
        </div>
        <div>
          <h3 class="text-lg font-bold text-slate-900">ยืนยันการลบข้อมูล</h3>
          <p class="text-xs text-slate-500 mt-0.5">การกระทำนี้ไม่สามารถย้อนกลับได้ ข้อมูลจะถูกลบออกจากฐานข้อมูลอย่างถาวร</p>
        </div>
      </div>

      <div class="mt-4 p-3 bg-slate-50 rounded-xl border border-slate-200 text-sm">
        <div class="text-xs text-slate-500">เหตุการณ์ที่ต้องการลบ:</div>
        <div class="font-bold text-slate-800 mt-0.5 truncate">{{ itemTitle }}</div>
        <div class="text-xs text-slate-400 mt-1">รหัสเหตุการณ์: #{{ itemId }}</div>
      </div>

      <div class="mt-6 flex items-center justify-end gap-3">
        <button
          type="button"
          @click="$emit('cancel')"
          :disabled="isDeleting"
          class="px-4 py-2 border border-slate-300 text-slate-700 text-sm font-semibold rounded-lg hover:bg-slate-50 transition-colors"
        >
          ยกเลิก
        </button>
        <button
          type="button"
          @click="$emit('confirm')"
          :disabled="isDeleting"
          class="px-4 py-2 bg-rose-600 hover:bg-rose-700 active:bg-rose-800 text-white text-sm font-semibold rounded-lg shadow-sm transition-colors flex items-center gap-2 disabled:opacity-50"
        >
          <Trash2 class="w-4 h-4" />
          <span>{{ isDeleting ? 'กำลังลบ...' : 'ยืนยันลบข้อมูล' }}</span>
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { AlertTriangle, Trash2 } from 'lucide-vue-next'

defineProps({
  isOpen: {
    type: Boolean,
    default: false
  },
  itemId: {
    type: [Number, String],
    default: ''
  },
  itemTitle: {
    type: String,
    default: ''
  },
  isDeleting: {
    type: Boolean,
    default: false
  }
})

defineEmits(['confirm', 'cancel'])
</script>
