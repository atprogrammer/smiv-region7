<template>
  <div class="space-y-6">
    <!-- Header -->
    <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-4 bg-white p-5 rounded-2xl border border-slate-200 shadow-sm">
      <div>
        <div class="flex items-center gap-2 mb-1">
          <span class="text-xs font-bold px-2 py-0.5 rounded-full bg-indigo-50 text-indigo-700 border border-indigo-200">
            เขตสุขภาพที่ 7 (4 จังหวัด)
          </span>
          <span
            v-if="isLoggedIn"
            class="text-xs font-bold px-2.5 py-0.5 rounded-full border flex items-center gap-1"
            :class="isAdmin ? 'bg-slate-900 text-amber-300 border-slate-700' : (isChildPsych ? 'bg-teal-50 text-teal-700 border-teal-200' : (isPsychHospital ? 'bg-purple-50 text-purple-700 border-purple-200' : 'bg-sky-50 text-sky-700 border-sky-200'))"
          >
            <span>สิทธิ์ปัจจุบัน: {{ currentUser.name }}</span>
          </span>
          <span
            v-else
            class="text-xs font-bold px-2.5 py-0.5 rounded-full border border-slate-200 bg-slate-100 text-slate-600 flex items-center gap-1"
          >
            <Lock class="w-3 h-3 text-slate-400" />
            <span>โหมดผู้เยี่ยมชม (อ่านอย่างเดียว)</span>
          </span>
        </div>
        <h1 class="text-xl sm:text-2xl font-black text-slate-900 tracking-tight">
          รายการเหตุการณ์ความรุนแรงในสังคม (SMIV)
        </h1>
        <p class="text-sm text-slate-500 mt-1">
          ค้นหา ตรวจสอบข้อมูล 2 ขั้นตอน (ศูนย์สุขภาพจิต &bull; รพ.จิตเวชขอนแก่น &bull; ส.เด็กอีสาน &lt;18 ปี) และดาวน์โหลดเอกสาร Word / PDF
        </p>
      </div>

      <!-- Action Buttons: Excel Import (All logged-in) + New Incident (All logged-in) -->
      <div class="self-start sm:self-auto flex flex-wrap items-center gap-2">
        <button
          v-if="isLoggedIn"
          type="button"
          @click="openImportModal"
          class="px-4 py-2.5 bg-blue-950 hover:bg-blue-900 text-sky-200 border border-blue-800 rounded-xl text-sm font-bold shadow-sm flex items-center gap-1.5 transition-all"
        >
          <FileSpreadsheet class="w-4 h-4" />
          <span>นำเข้า Excel (.xlsx)</span>
        </button>

        <NuxtLink
          v-if="isLoggedIn"
          to="/incidents/new"
          class="px-4 py-2.5 bg-gradient-to-r from-blue-600 to-cyan-500 hover:from-blue-700 hover:to-cyan-600 active:scale-98 text-white rounded-xl text-sm font-bold shadow-sm shadow-blue-500/20 flex items-center gap-1.5 transition-all"
        >
          <Plus class="w-4 h-4" />
          <span>บันทึกเหตุการณ์ใหม่</span>
        </NuxtLink>
        <NuxtLink
          v-else-if="!isLoggedIn"
          to="/login?redirect=/incidents/new"
          class="px-4 py-2 rounded-xl border border-slate-300 bg-white hover:bg-slate-50 text-slate-700 text-xs sm:text-sm font-bold shadow-xs flex items-center gap-1.5 transition-all"
          title="เข้าสู่ระบบเพื่อบันทึกเหตุการณ์ใหม่"
        >
          <Lock class="w-4 h-4 text-indigo-600" />
          <span>เข้าสู่ระบบเพื่อบันทึกใหม่</span>
        </NuxtLink>
      </div>
    </div>

    <!-- Guest Mode Banner -->
    <div
      v-if="!isLoggedIn"
      class="p-4 rounded-2xl bg-indigo-50/70 border border-indigo-200 text-indigo-950 flex flex-col sm:flex-row items-start sm:items-center justify-between gap-3 shadow-xs"
    >
      <div class="flex items-center gap-2.5">
        <Lock class="w-5 h-5 text-indigo-600 shrink-0" />
        <div class="text-xs sm:text-sm leading-relaxed">
          <strong class="font-bold">โหมดผู้เยี่ยมชม:</strong> ท่านสามารถค้นหา ดูข้อมูลเหตุการณ์ และดาวน์โหลดรายงานราชการได้ หากต้องการเพิ่ม แก้ไข หรือลบข้อมูล กรุณาเข้าสู่ระบบ
        </div>
      </div>
      <NuxtLink
        to="/login?redirect=/incidents"
        class="px-4 py-2 rounded-xl bg-indigo-600 hover:bg-indigo-700 text-white text-xs font-bold shrink-0 transition-colors flex items-center gap-1.5 shadow-xs"
      >
        <LogIn class="w-3.5 h-3.5" />
        <span>เข้าสู่ระบบ</span>
      </NuxtLink>
    </div>

    <!-- Toast Notification -->
    <div
      v-if="toastMessage"
      class="p-4 rounded-xl bg-emerald-50 border border-emerald-200 text-emerald-800 text-sm font-semibold flex items-center justify-between shadow-sm animate-in fade-in"
    >
      <div class="flex items-center gap-2">
        <CheckCircle class="w-4 h-4 text-emerald-600" />
        <span>{{ toastMessage }}</span>
      </div>
      <button @click="toastMessage = ''" class="text-emerald-600 hover:text-emerald-800 text-xs">ปิด</button>
    </div>

    <!-- Filters Bar -->
    <div class="bg-white p-4 rounded-2xl border border-slate-200 shadow-sm flex flex-col md:flex-row gap-3 items-center">
      <div class="flex-1 w-full relative">
        <Search class="w-4 h-4 text-slate-400 absolute left-3.5 top-3" />
        <input
          v-model="searchQuery"
          @input="debounceSearch"
          type="text"
          placeholder="ค้นหาชื่อสถานการณ์, จุดเกิดเหตุ, หรือลักษณะเหตุการณ์..."
          class="w-full pl-10 pr-3.5 py-2 bg-slate-50 border border-slate-300 rounded-xl text-sm focus:ring-2 focus:ring-sky-500"
        />
      </div>

      <div class="flex flex-wrap sm:flex-nowrap gap-2 w-full md:w-auto">
        <!-- Age group filter -->
        <select
          v-model="selectedAgeGroup"
          @change="fetchIncidents"
          class="px-3 py-2 bg-slate-50 border border-slate-300 rounded-xl text-sm text-slate-700 font-medium focus:ring-2 focus:ring-sky-500 cursor-pointer"
        >
          <option value="">ทุกช่วงอายุ</option>
          <option value="under18">ต่ำกว่า 18 ปี (ส.เด็กอีสาน)</option>
          <option value="adult_or_unknown">18 ปีขึ้นไป / ไม่ระบุ (รพ.จิตเวชฯ)</option>
        </select>

        <!-- Verification status filter -->
        <select
          v-model="selectedVerificationStatus"
          @change="fetchIncidents"
          class="px-3 py-2 bg-slate-50 border border-slate-300 rounded-xl text-sm text-slate-700 font-medium focus:ring-2 focus:ring-sky-500 cursor-pointer"
        >
          <option value="">ทุกสถานะตรวจสอบ</option>
          <option value="pending">🟡 รอตรวจสอบ (Step 2)</option>
          <option value="verified">🟢 รับรองผลทางจิตเวชแล้ว</option>
        </select>

        <select
          v-model="selectedProvince"
          @change="fetchIncidents"
          class="px-3 py-2 bg-slate-50 border border-slate-300 rounded-xl text-sm text-slate-700 font-medium focus:ring-2 focus:ring-sky-500 cursor-pointer"
        >
          <option value="">ทุกจังหวัด (เขต 7)</option>
          <option value="ขอนแก่น">ขอนแก่น</option>
          <option value="ร้อยเอ็ด">ร้อยเอ็ด</option>
          <option value="มหาสารคาม">มหาสารคาม</option>
          <option value="กาฬสินธุ์">กาฬสินธุ์</option>
        </select>

        <select
          v-model="selectedYear"
          @change="fetchIncidents"
          class="px-3 py-2 bg-slate-50 border border-slate-300 rounded-xl text-sm text-slate-700 font-medium focus:ring-2 focus:ring-sky-500 cursor-pointer"
        >
          <option value="">ทุกปีงบประมาณ</option>
          <option value="2570">ปีงบ 2570</option>
          <option value="2569">ปีงบ 2569</option>
          <option value="2568">ปีงบ 2568</option>
        </select>
      </div>
    </div>

    <!-- Incidents Table -->
    <div class="bg-white rounded-2xl border border-slate-200 shadow-sm overflow-hidden">
      <div v-if="loading" class="py-16 text-center text-slate-400">
        <div class="animate-spin w-8 h-8 border-4 border-sky-600 border-t-transparent rounded-full mx-auto mb-3"></div>
        <p class="text-sm">กำลังโหลดข้อมูลเหตุการณ์...</p>
      </div>

      <div v-else-if="incidents.length === 0" class="py-16 text-center text-slate-400">
        <FileX class="w-12 h-12 mx-auto mb-3 opacity-30" />
        <p class="text-base font-semibold text-slate-600">ไม่พบข้อมูลเหตุการณ์</p>
        <p class="text-xs text-slate-400 mt-1">ลองเปลี่ยนคำค้นหาหรือตัวกรองจังหวัด/ปีงบประมาณ</p>
      </div>

      <div v-else class="overflow-x-auto">
        <table class="w-full text-left border-collapse text-sm">
          <thead>
            <tr class="bg-slate-50 border-b border-slate-200 text-xs font-bold text-slate-500 uppercase tracking-wider">
              <th class="px-4 py-3">รหัส</th>
              <th class="px-4 py-3">วัน/เวลาเกิดเหตุ</th>
              <th class="px-4 py-3">สถานการณ์ / สถานที่เกิดเหตุ</th>
              <th class="px-4 py-3">จังหวัด</th>
              <th class="px-4 py-3 text-center">เสียชีวิต</th>
              <th class="px-4 py-3 text-center">บาดเจ็บ</th>
              <th class="px-4 py-3 text-center">ประวัติจิตเวช (Step 2)</th>
              <th class="px-4 py-3 text-right">การจัดการ</th>
            </tr>
          </thead>
          <tbody class="divide-y divide-slate-100">
            <tr
              v-for="item in incidents"
              :key="item.id"
              class="hover:bg-slate-50/80 transition-colors"
            >
              <td class="px-4 py-3.5 whitespace-nowrap text-xs font-mono font-bold text-slate-400">
                #{{ item.id }}
              </td>

              <td class="px-4 py-3.5 whitespace-nowrap text-xs font-medium text-slate-700">
                {{ formatDate(item.incident_date) }}<br/>
                <span class="text-slate-400 font-normal">{{ item.incident_time ? item.incident_time + ' น.' : '-' }}</span>
              </td>

              <td class="px-4 py-3.5 font-bold text-slate-900 max-w-sm">
                <NuxtLink :to="`/incidents/${item.id}`" class="hover:text-sky-600 flex items-center gap-1.5 flex-wrap">
                  <span>{{ item.title }}</span>
                  <span
                    v-if="item.perpetrator_age !== null && item.perpetrator_age !== undefined && item.perpetrator_age < 18"
                    class="px-1.5 py-0.2 rounded-md bg-teal-100 text-teal-800 text-[10px] font-extrabold border border-teal-200"
                  >
                    &lt;18 ปี ({{ item.perpetrator_age }} ปี)
                  </span>
                  <span
                    v-if="isStep2Verifier && item.verification_status !== 'verified' && ((isChildPsych && item.perpetrator_age !== null && item.perpetrator_age < 18) || (isPsychHospital && (item.perpetrator_age === null || item.perpetrator_age === undefined || item.perpetrator_age >= 18)))"
                    class="px-1.5 py-0.2 rounded-md text-[10px] font-extrabold"
                    :class="isChildPsych ? 'bg-teal-600 text-white' : 'bg-purple-100 text-purple-700'"
                  >
                    รอตรวจ
                  </span>
                </NuxtLink>
                <div class="text-xs font-normal text-slate-400 truncate max-w-xs mt-0.5">
                  {{ item.incident_location || '-' }}
                </div>
                <div v-if="item.created_by_agency || item.created_by_username" class="text-[10px] font-medium text-blue-600/80 mt-0.5 truncate max-w-xs">
                  ผู้บันทึก: {{ item.created_by_agency || item.created_by_username }}
                </div>
              </td>

              <td class="px-4 py-3.5 whitespace-nowrap text-xs">
                <span class="font-bold text-slate-800">{{ item.province }}</span><br/>
                <span class="text-slate-400">{{ item.health_region }}</span>
              </td>

              <td class="px-4 py-3.5 text-center whitespace-nowrap">
                <span
                  class="px-2.5 py-0.5 rounded-full text-xs font-black"
                  :class="item.total_deaths > 0 ? 'bg-rose-100 text-rose-700' : 'text-slate-400'"
                >
                  {{ item.total_deaths }}
                </span>
              </td>

              <td class="px-4 py-3.5 text-center whitespace-nowrap">
                <span
                  class="px-2.5 py-0.5 rounded-full text-xs font-black"
                  :class="item.total_injured > 0 ? 'bg-amber-100 text-amber-700' : 'text-slate-400'"
                >
                  {{ item.total_injured }}
                </span>
              </td>

              <!-- Verification Status Badge (Step 2) -->
              <td class="px-4 py-3.5 text-center whitespace-nowrap">
                <span
                  v-if="item.verification_status === 'verified'"
                  class="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-xs font-bold bg-emerald-50 text-emerald-700 border border-emerald-200"
                  :title="`รับรองโดย ${item.verified_by_name || 'รพ.จิตเวชขอนแก่น'} เมื่อ ${item.verified_at || '-'}`"
                >
                  <CheckCircle2 class="w-3.5 h-3.5 text-emerald-600" />
                  <span>รับรองแล้ว</span>
                </span>
                <span
                  v-else-if="item.perpetrator_age !== null && item.perpetrator_age !== undefined && item.perpetrator_age < 18"
                  class="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-xs font-bold bg-teal-50 text-teal-700 border border-teal-200"
                >
                  <Clock class="w-3.5 h-3.5 text-teal-600" />
                  <span>รอ ส.เด็กอีสาน</span>
                </span>
                <span
                  v-else
                  class="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-xs font-bold bg-amber-50 text-amber-700 border border-amber-200"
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

              <td class="px-4 py-3.5 text-right whitespace-nowrap">
                <div class="flex items-center justify-end gap-1.5">
                  <!-- Unified Edit Button (All logged-in roles can edit sections 1-11) -->
                  <NuxtLink
                    v-if="isLoggedIn"
                    :to="`/incidents/${item.id}`"
                    class="px-2.5 py-1 text-xs font-semibold rounded-lg border border-blue-200 bg-blue-50/70 hover:bg-blue-100 text-blue-700 flex items-center gap-1"
                    title="ดูและแก้ไขข้อมูล (ข้อ 1–11)"
                  >
                    <Edit class="w-3.5 h-3.5" />
                    <span>{{ isPsychHospital && item.sat_approval_status !== 'approved' ? 'ตรวจ/Approve' : 'แก้ไข' }}</span>
                  </NuxtLink>

                  <!-- Guest (View only) -->
                  <NuxtLink
                    v-else
                    :to="`/incidents/${item.id}`"
                    class="px-2.5 py-1 text-xs font-medium rounded-lg border border-slate-200 hover:bg-slate-100 text-slate-700 flex items-center gap-1"
                    title="ดูรายละเอียดข้อมูล"
                  >
                    <Eye class="w-3.5 h-3.5 text-slate-500" />
                    <span>ดูข้อมูล</span>
                  </NuxtLink>

                  <!-- Word & PDF Export (Gated by SAT Approval + Auth) -->
                  <template v-if="item.sat_approval_status === 'approved'">
                    <button
                      type="button"
                      @click="handleExport(item.id, 'docx')"
                      class="px-2.5 py-1 text-xs font-semibold rounded-lg bg-blue-50 text-blue-700 hover:bg-blue-100 transition-colors flex items-center gap-1"
                      title="ดาวน์โหลด Word (.docx)"
                    >
                      <FileText class="w-3.5 h-3.5" />
                      <span>Word</span>
                    </button>

                    <button
                      type="button"
                      @click="handleExport(item.id, 'pdf')"
                      class="px-2.5 py-1 text-xs font-semibold rounded-lg bg-red-50 text-red-700 hover:bg-red-100 transition-colors flex items-center gap-1"
                      title="ดาวน์โหลด PDF"
                    >
                      <FileDown class="w-3.5 h-3.5" />
                      <span>PDF</span>
                    </button>
                  </template>
                  <span
                    v-else
                    class="px-2.5 py-1 text-xs font-semibold rounded-lg bg-slate-100 text-slate-400 border border-slate-200 flex items-center gap-1 cursor-not-allowed"
                    title="รอ หน.ทีม SAT (รพจ.ขอนแก่น) กด Approve ก่อนดาวน์โหลดส่งส่วนกลาง (PM กบบส.)"
                  >
                    <span>🔒 รอ Approve</span>
                  </span>

                  <!-- Delete button (Owner or Admin 07 ONLY) -->
                  <button
                    v-if="canDeleteIncident(item)"
                    type="button"
                    @click="promptDelete(item)"
                    class="px-2 py-1 text-xs font-semibold rounded-lg text-rose-600 hover:bg-rose-50 hover:text-rose-700 transition-colors ml-1"
                    title="ลบเหตุการณ์นี้"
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

    <!-- Delete Confirmation Modal -->
    <ConfirmDeleteModal
      :isOpen="isDeleteModalOpen"
      :itemId="deletingItem?.id"
      :itemTitle="deletingItem?.title"
      :isDeleting="isDeleting"
      @confirm="handleConfirmDelete"
      @cancel="isDeleteModalOpen = false"
    />

    <!-- Admin Excel Import Modal -->
    <div v-if="isImportModalOpen" class="fixed inset-0 z-50 overflow-y-auto bg-slate-900/60 backdrop-blur-sm flex items-center justify-center p-4">
      <div class="bg-white rounded-2xl max-w-lg w-full p-6 shadow-2xl border border-slate-200 space-y-4">
        <div class="flex items-center justify-between border-b border-slate-100 pb-3">
          <div class="flex items-center gap-2.5">
            <div class="w-9 h-9 rounded-xl bg-slate-900 text-amber-400 flex items-center justify-center">
              <FileSpreadsheet class="w-5 h-5" />
            </div>
            <div>
              <h3 class="text-base font-extrabold text-slate-900">นำเข้าข้อมูลจากไฟล์ Excel (.xlsx)</h3>
              <p class="text-xs text-slate-500">รองรับไฟล์รูปแบบมาตรฐาน SMIV Region7.xlsx (Sheet1)</p>
            </div>
          </div>
          <button type="button" @click="isImportModalOpen = false" class="text-slate-400 hover:text-slate-700 text-sm font-bold px-2 py-1">✕</button>
        </div>

        <div class="space-y-3 text-xs">
          <div>
            <label class="block font-bold text-slate-700 mb-1.5">เลือกไฟล์ Excel (.xlsx)</label>
            <input
              type="file"
              accept=".xlsx"
              @change="onExcelFileChange"
              class="w-full text-xs text-slate-700 file:mr-3 file:py-2 file:px-3.5 file:rounded-lg file:border-0 file:text-xs file:font-bold file:bg-indigo-50 file:text-indigo-700 hover:file:bg-indigo-100 border border-slate-300 rounded-xl p-1.5"
            />
          </div>

          <div class="space-y-2">
            <label class="block font-bold text-slate-700">รูปแบบการนำเข้า</label>
            <label class="flex items-start gap-2.5 p-3 rounded-xl border cursor-pointer" :class="importMode === 'append' ? 'border-indigo-400 bg-indigo-50/50' : 'border-slate-200'">
              <input type="radio" value="append" v-model="importMode" class="mt-0.5 text-indigo-600" />
              <div>
                <div class="font-bold text-slate-900">เพิ่มต่อจากข้อมูลเดิม (Append — ข้ามข้อมูลซ้ำอัตโนมัติ)</div>
                <div class="text-slate-500 mt-0.5">เก็บข้อมูลที่มีอยู่ในระบบไว้ทั้งหมด และข้ามรายการซ้ำให้อัตโนมัติ (ปลอดภัย ไม่เบิ้ล)</div>
              </div>
            </label>

            <label v-if="isAdmin" class="flex items-start gap-2.5 p-3 rounded-xl border cursor-pointer" :class="importMode === 'replace' ? 'border-rose-400 bg-rose-50/60' : 'border-slate-200'">
              <input type="radio" value="replace" v-model="importMode" class="mt-0.5 text-rose-600" />
              <div>
                <div class="font-bold text-rose-800">ล้างข้อมูลเดิมทั้งหมดแล้วนำเข้าใหม่ (Replace — เฉพาะ Admin 07)</div>
                <div class="text-rose-600 mt-0.5">คำเตือน: ข้อมูลเหตุการณ์เดิมทั้งหมดในฐานข้อมูลจะถูกลบและแทนที่ด้วยไฟล์นี้</div>
              </div>
            </label>
            <div v-else class="p-2.5 rounded-xl bg-blue-50 border border-blue-200 text-blue-800 text-[11px] font-medium">
              ระบบล็อกเป็นโหมดเพิ่มต่อ (Append) อัตโนมัติ เพื่อป้องกันการลบข้อมูลที่หน่วยงานอื่นบันทึกไว้
            </div>
          </div>

          <div v-if="importError" class="p-3 rounded-xl bg-rose-50 border border-rose-200 text-rose-800 font-semibold">
            {{ importError }}
          </div>
        </div>

        <div class="pt-2 flex items-center justify-end gap-2.5 border-t border-slate-100">
          <button type="button" @click="isImportModalOpen = false" :disabled="isImporting" class="px-4 py-2 rounded-xl border border-slate-300 text-slate-700 text-xs font-bold hover:bg-slate-50">
            ยกเลิก
          </button>
          <button
            type="button"
            @click="handleImportExcel"
            :disabled="isImporting || !selectedExcelFile"
            class="px-5 py-2 rounded-xl bg-slate-900 hover:bg-slate-800 text-amber-300 text-xs font-bold flex items-center gap-1.5 disabled:opacity-50"
          >
            <Upload class="w-3.5 h-3.5" />
            <span>{{ isImporting ? 'กำลังนำเข้าข้อมูล...' : 'เริ่มนำเข้าข้อมูล' }}</span>
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import {
  Plus,
  Search,
  FileX,
  FileText,
  FileDown,
  FileSpreadsheet,
  Upload,
  Edit,
  Trash2,
  CheckCircle,
  CheckCircle2,
  Clock,
  Activity,
  Lock,
  LogIn,
  Eye
} from 'lucide-vue-next'
import ConfirmDeleteModal from '~/components/ConfirmDeleteModal.vue'
import { useAuth } from '~/composables/useAuth'
import { useApi } from '~/composables/useApi'

const { isLoggedIn, currentUser, isMHC, isPsychHospital, isChildPsych, isAdmin, isStep2Verifier, canDeleteIncident, token } = useAuth()
const { apiUrl, downloadAuthorizedFile } = useApi()

const handleExport = async (id, fmt) => {
  try {
    await downloadAuthorizedFile(`/api/incidents/${id}/export/${fmt}`, `SMIV_${id}.${fmt}`, token.value)
  } catch (e) {
    alert(e.message || 'ดาวน์โหลดไม่สำเร็จ')
  }
}

const incidents = ref([])
const loading = ref(true)
const searchQuery = ref('')
const selectedProvince = ref('')
const selectedYear = ref('')
const selectedVerificationStatus = ref('')
const selectedAgeGroup = ref('')

// Delete state
const isDeleteModalOpen = ref(false)
const deletingItem = ref(null)
const isDeleting = ref(false)
const toastMessage = ref('')

// Admin Excel Import state
const isImportModalOpen = ref(false)
const selectedExcelFile = ref(null)
const importMode = ref('append')
const isImporting = ref(false)
const importError = ref('')

const openImportModal = () => {
  selectedExcelFile.value = null
  importMode.value = 'append'
  importError.value = ''
  isImportModalOpen.value = true
}

const onExcelFileChange = (e) => {
  const f = e.target?.files?.[0]
  selectedExcelFile.value = f || null
  importError.value = ''
}

const handleImportExcel = async () => {
  if (!selectedExcelFile.value) return
  if (importMode.value === 'replace') {
    if (!confirm('ยืนยันล้างข้อมูลเหตุการณ์เดิมทั้งหมดและนำเข้าใหม่จากไฟล์ Excel นี้?')) return
  }
  isImporting.value = true
  importError.value = ''
  try {
    const fd = new FormData()
    fd.append('file', selectedExcelFile.value)
    fd.append('mode', importMode.value)
    const res = await $fetch('/api/incidents/import-excel', {
      method: 'POST',
      body: fd
    })
    isImportModalOpen.value = false
    toastMessage.value = `นำเข้าใหม่ ${res.imported_count} รายการ | ข้ามข้อมูลซ้ำ ${res.skipped_count || 0} รายการ (เคส <18 ปี: ${res.under18_count} รายการ, รวมในระบบ ${res.total_in_db} รายการ)`
    setTimeout(() => { toastMessage.value = '' }, 6000)
    await fetchIncidents()
  } catch (err) {
    importError.value = err.data?.detail || err.message || 'เกิดข้อผิดพลาดในการนำเข้าไฟล์'
  } finally {
    isImporting.value = false
  }
}

let searchTimeout = null

const fetchIncidents = async () => {
  if (!isLoggedIn.value) {
    incidents.value = []
    loading.value = false
    return
  }
  loading.value = true
  try {
    const params = new URLSearchParams()
    if (searchQuery.value) params.append('search', searchQuery.value)
    if (selectedProvince.value) params.append('province', selectedProvince.value)
    if (selectedYear.value) params.append('fiscal_year', selectedYear.value)
    if (selectedVerificationStatus.value) params.append('verification_status', selectedVerificationStatus.value)
    if (selectedAgeGroup.value) params.append('age_group', selectedAgeGroup.value)

    const res = await $fetch(`/api/incidents?${params.toString()}`, {
      headers: token.value ? { Authorization: `Bearer ${token.value}` } : {}
    })
    incidents.value = res || []
  } catch (e) {
    console.error('Failed to fetch incidents:', e)
  } finally {
    loading.value = false
  }
}

const debounceSearch = () => {
  clearTimeout(searchTimeout)
  searchTimeout = setTimeout(() => {
    fetchIncidents()
  }, 300)
}

const promptDelete = (item) => {
  if (!isLoggedIn.value) {
    alert('กรุณาเข้าสู่ระบบก่อนลบข้อมูล')
    navigateTo('/login?redirect=/incidents')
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
    toastMessage.value = `ลบเหตุการณ์ "${deletingItem.value.title}" สำเร็จแล้ว`
    setTimeout(() => { toastMessage.value = '' }, 4000)
    await fetchIncidents()
  } catch (e) {
    alert('เกิดข้อผิดพลาดในการลบ: ' + (e.data?.detail || e.message))
  } finally {
    isDeleting.value = false
    deletingItem.value = null
  }
}

onMounted(() => {
  fetchIncidents()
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
