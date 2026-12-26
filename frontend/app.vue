<template>
  <div class="min-h-screen dmh-digital-bg flex flex-col font-sarabun text-slate-800">
    <Navbar />
    <main class="flex-1 w-full max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
      <NuxtPage />
    </main>
    <footer class="bg-white/85 backdrop-blur-sm border-t border-blue-100 py-4 text-center text-xs text-slate-500">
      SMIV (Serious Mental Illness with High Risk to Violence) © {{ new Date().getFullYear() }} — เขตสุขภาพที่ 7 กระทรวงสาธารณสุข
    </footer>
  </div>
</template>

<script setup>
import Navbar from '~/components/Navbar.vue'
</script>
