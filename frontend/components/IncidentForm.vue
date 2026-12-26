<template>
  <form @submit.prevent="handleSubmit" class="space-y-6">
    <!-- View Switcher Tabs: Form Input vs Live A4 Document Preview -->
    <div class="flex items-center justify-between border-b border-slate-200 pb-3">
      <div class="flex items-center gap-2">
        <button
          type="button"
          @click="activeTab = 'form'"
          class="px-4 py-2 text-sm font-semibold rounded-xl transition-all flex items-center gap-2"
          :class="activeTab === 'form' ? 'bg-sky-600 text-white shadow-sm' : 'bg-white text-slate-700 hover:bg-slate-100 border border-slate-200'"
        >
          <Edit3 class="w-4 h-4" />
          <span>ฟอร์มบันทึกข้อมูล (11 ข้อ)</span>
        </button>
        <button
          type="button"
          @click="activeTab = 'preview'"
          class="px-4 py-2 text-sm font-semibold rounded-xl transition-all flex items-center gap-2"
          :class="activeTab === 'preview' ? 'bg-sky-600 text-white shadow-sm' : 'bg-white text-slate-700 hover:bg-slate-100 border border-slate-200'"
        >
          <Eye class="w-4 h-4" />
          <span>ดูตัวอย่างหน้ากระดาษ A4</span>
        </button>
      </div>
    </div>

    <!-- 2-Step Workflow Status Ribbon -->
    <div class="bg-gradient-to-r from-sky-50 via-indigo-50 to-purple-50 border border-indigo-100 rounded-2xl p-4 shadow-xs">
      <div class="flex flex-col md:flex-row items-start md:items-center justify-between gap-3">
        <div class="flex items-center gap-3">
          <div class="w-10 h-10 rounded-xl bg-indigo-600 text-white flex items-center justify-center shrink-0 shadow-xs">
            <Workflow class="w-5 h-5" />
          </div>
          <div>
            <h5 class="text-sm font-bold text-slate-900 flex flex-wrap items-center gap-2">
              <span>กระบวนการทำงาน 2 ขั้นตอน (2-Step Verification)</span>
              <span
                class="text-xs px-2.5 py-0.5 rounded-full font-bold"
                :class="formData.verification_status === 'verified'
                  ? 'bg-emerald-100 text-emerald-800 border border-emerald-200'
                  : 'bg-amber-100 text-amber-800 border border-amber-200'"
              >
                {{ formData.verification_status === 'verified' ? '🟢 รับรองผลทางจิตเวชแล้ว' : '🟡 รอ รพ.จิตเวชตรวจสอบ (Step 2)' }}
              </span>
            </h5>
            <p class="text-xs text-slate-600 mt-0.5">
              Step 1 (ข้อ 1–3, 9–11): ศูนย์สุขภาพจิตที่ 7 &bull; Step 2 (ข้อ 4–8):
              <span v-if="isTargetUnder18" class="font-bold text-teal-700">ส.เด็กอีสาน (เคสอายุ &lt; 18 ปี)</span>
              <span v-else class="font-bold text-purple-700">รพ.จิตเวชขอนแก่นฯ (อายุ 18 ปีขึ้นไป)</span>
            </p>
          </div>
        </div>

        <div class="flex items-center gap-2 text-xs">
          <span class="text-slate-500 font-medium">สิทธิ์ปัจจุบัน:</span>
          <span
            v-if="!isLoggedIn"
            class="px-3 py-1 rounded-xl font-bold border border-slate-300 bg-slate-100 text-slate-700 flex items-center gap-1.5"
          >
            <Lock class="w-3.5 h-3.5 text-slate-500" />
            ผู้เยี่ยมชม (อ่านอย่างเดียว)
          </span>
          <span
            v-else
            class="px-3 py-1 rounded-xl font-bold border flex items-center gap-1.5"
            :class="isAdmin ? 'bg-slate-900 text-amber-300 border-slate-700' : (isChildPsych ? 'bg-teal-100 text-teal-900 border-teal-300' : (isPsychHospital ? 'bg-purple-100 text-purple-900 border-purple-300' : 'bg-sky-100 text-sky-900 border-sky-300'))"
          >
            <span class="w-2 h-2 rounded-full" :class="isAdmin ? 'bg-amber-400' : (isChildPsych ? 'bg-teal-600' : (isPsychHospital ? 'bg-purple-600' : 'bg-sky-600'))"></span>
            {{ currentUser.name }}
          </span>
        </div>
      </div>
    </div>

    <!-- TAB 1: FORM INPUT -->
    <div v-show="activeTab === 'form'" class="space-y-6">
      <!-- Guest Permission Banner -->
      <div
        v-if="isFormReadOnly"
        class="p-4 rounded-2xl bg-amber-50 border-2 border-amber-200 text-amber-950 shadow-sm flex items-start justify-between gap-3"
      >
        <div class="flex items-start gap-3">
          <div class="p-2 rounded-xl bg-amber-600 text-white shrink-0 mt-0.5">
            <Lock class="w-5 h-5" />
          </div>
          <div>
            <h5 class="text-sm font-extrabold text-amber-900">โหมดอ่านอย่างเดียว (ยังไม่ได้เข้าสู่ระบบ)</h5>
            <p class="text-xs text-amber-800 mt-1">การเพิ่ม ลบ หรือแก้ไขข้อมูล ต้องผ่านการเข้าสู่ระบบก่อนเท่านั้น</p>
          </div>
        </div>
        <NuxtLink
          :to="'/login?redirect=' + $route.fullPath"
          class="px-4 py-2 rounded-xl bg-amber-600 hover:bg-amber-700 text-white text-xs font-bold shrink-0 flex items-center gap-1.5"
        >
          <LogIn class="w-3.5 h-3.5" />
          <span>เข้าสู่ระบบ</span>
        </NuxtLink>
      </div>

      <!-- Admin Full Access Banner -->
      <div
        v-else-if="isAdmin"
        class="p-4 rounded-2xl border-2 border-slate-700 bg-slate-900 text-white shadow-sm flex items-start gap-3"
      >
        <div class="p-2 rounded-xl bg-amber-400 text-slate-950 shrink-0 mt-0.5">
          <ShieldCheck class="w-5 h-5" />
        </div>
        <div class="flex-1">
          <h5 class="text-sm font-extrabold flex flex-wrap items-center gap-2">
            <span>สิทธิ์ผู้ดูแลระบบ (Admin)</span>
            <span class="px-2.5 py-0.5 rounded-full text-[11px] bg-amber-400/20 text-amber-300 border border-amber-400/40 font-extrabold">
              เข้าถึงได้ครบทุกข้อ (1–11) ทุกช่วงอายุ
            </span>
          </h5>
          <p class="text-xs text-slate-300 mt-1">
            ท่านสามารถดู แก้ไข ตรวจสอบประวัติข้อ 4–8 และรับรองผลได้ทุกเคสโดยไม่จำกัดช่วงอายุ
          </p>
        </div>
      </div>

      <!-- Step 2 Banner (Psychiatric Hospital or Child Psych Northeast) -->
      <div
        v-else-if="isStep2Verifier"
        class="p-4 rounded-2xl border-2 shadow-sm flex items-start gap-3"
        :class="!isStep2Authorized
          ? 'bg-rose-50 border-rose-200 text-rose-950'
          : (isChildPsych ? 'bg-teal-50 border-teal-200 text-teal-950' : 'bg-purple-50 border-purple-200 text-purple-950')"
      >
        <div
          class="p-2 rounded-xl text-white shrink-0 mt-0.5"
          :class="!isStep2Authorized ? 'bg-rose-600' : (isChildPsych ? 'bg-teal-600' : 'bg-purple-600')"
        >
          <Lock v-if="!isStep2Authorized" class="w-5 h-5" />
          <ShieldCheck v-else class="w-5 h-5" />
        </div>
        <div class="flex-1">
          <h5 class="text-sm font-extrabold flex flex-wrap items-center gap-2">
            <span>สิทธิ์ใช้งาน: {{ currentUser.agency }} (Step 2 Verification)</span>
            <span
              v-if="isStep2Authorized"
              class="px-2.5 py-0.5 rounded-full text-[11px] font-extrabold"
              :class="isChildPsych ? 'bg-teal-200 text-teal-900' : 'bg-purple-200 text-purple-900'"
            >
              แก้ไขข้อ 4–8
            </span>
            <span v-else class="px-2.5 py-0.5 rounded-full text-[11px] bg-rose-200 text-rose-900 font-extrabold">
              อ่านอย่างเดียว (ข้ามช่วงอายุ)
            </span>
          </h5>
          <p v-if="!isStep2Authorized" class="text-xs text-rose-800 mt-1">
            <span v-if="isChildPsych">เคสนี้อายุผู้ก่อเหตุ <strong>18 ปีขึ้นไป (หรือไม่ระบุอายุ)</strong> — อยู่ภายใต้ความรับผิดชอบของ <strong>รพ.จิตเวชขอนแก่นราชนครินทร์</strong> สิทธิ์ ส.เด็กอีสาน สามารถตรวจสอบได้เฉพาะเคสอายุต่ำกว่า 18 ปีเท่านั้น</span>
            <span v-else>เคสนี้อายุผู้ก่อเหตุ <strong>{{ formData.perpetrator_age }} ปี (ต่ำกว่า 18 ปี)</strong> — อยู่ภายใต้ความรับผิดชอบของ <strong>ส.เด็กอีสาน</strong> สิทธิ์ รพ.จิตเวชฯ ไม่สามารถแก้ไขเคสเด็กและวัยรุ่นได้</span>
          </p>
          <p v-else class="text-xs mt-1" :class="isChildPsych ? 'text-teal-800' : 'text-purple-800'">
            ท่านสามารถบันทึกและแก้ไขข้อมูลได้<strong>เฉพาะในข้อ 4–8 (ประวัติผู้ก่อเหตุ, ปัจจัยกระตุ้น, 5 สัญญาณเตือน, การช่วยเหลือผู้ก่อเหตุ และแผนติดตามดูแล)</strong> เท่านั้น ส่วนอื่นแสดงผลแบบอ่านอย่างเดียว
          </p>
        </div>
      </div>

      <!-- =============================================================== -->
      <!-- HEADER: ข้อมูลสถานการณ์และพื้นที่ -->
      <!-- =============================================================== -->
      <div class="bg-white rounded-xl border border-slate-200 p-6 shadow-sm">
        <div class="flex items-center justify-between border-b pb-2 mb-4">
          <h4 class="font-bold text-sky-700 text-base flex items-center gap-2">
            <Info class="w-5 h-5" />
            <span>ข้อมูลสถานการณ์และพื้นที่ (ส่วนหัวแบบฟอร์ม)</span>
          </h4>
          <span v-if="isPsychHospital" class="text-xs px-2.5 py-1 rounded-full bg-slate-100 text-slate-600 font-semibold border border-slate-200 flex items-center gap-1">
            <Lock class="w-3 h-3" /> อ่านอย่างเดียว
          </span>
        </div>

        <div class="grid grid-cols-1 md:grid-cols-12 gap-4">
          <div class="md:col-span-12">
            <label class="block text-sm font-semibold text-slate-700 mb-1">
              สถานการณ์ / หัวข้อเหตุการณ์ <span v-if="!isPsychHospital" class="text-red-500">*</span>
            </label>
            <input
              v-model="formData.title"
              type="text"
              :required="!isPsychHospital"
              :disabled="isMhcSectionDisabled"
              placeholder="เช่น กรณีบุคคลคลุ้มคลั่งใช้อาวุธทำร้ายประชาชน อ.เมือง จ.ขอนแก่น"
              class="w-full px-3.5 py-2 border rounded-lg text-sm"
              :class="mhcInputClass"
            />
          </div>

          <div class="md:col-span-3">
            <label class="block text-sm font-semibold text-slate-700 mb-1">
              ที่จังหวัด (เขตสุขภาพที่ 7) <span v-if="!isStep2Verifier" class="text-red-500">*</span>
            </label>
            <select v-model="formData.province" :required="!isStep2Verifier" :disabled="isMhcSectionDisabled" class="w-full px-3.5 py-2 border rounded-lg text-sm" :class="mhcInputClass">
              <option value="ขอนแก่น">ขอนแก่น</option>
              <option value="ร้อยเอ็ด">ร้อยเอ็ด</option>
              <option value="มหาสารคาม">มหาสารคาม</option>
              <option value="กาฬสินธุ์">กาฬสินธุ์</option>
            </select>
          </div>

          <div class="md:col-span-3">
            <label class="block text-sm font-semibold text-slate-700 mb-1">เขตสุขภาพ</label>
            <input v-model="formData.health_region" type="text" readonly class="w-full px-3.5 py-2 border border-slate-200 rounded-lg bg-slate-100 text-slate-600 text-sm cursor-not-allowed font-medium" />
          </div>

          <div class="md:col-span-3">
            <label class="block text-sm font-semibold text-slate-700 mb-1">เพศผู้ก่อเหตุ</label>
            <select v-model="formData.perpetrator_gender" :disabled="isMhcSectionDisabled" class="w-full px-3.5 py-2 border rounded-lg text-sm" :class="mhcInputClass">
              <option value="">ไม่ระบุ</option>
              <option value="ชาย">ชาย</option>
              <option value="หญิง">หญิง</option>
            </select>
          </div>

          <div class="md:col-span-3">
            <label class="block text-sm font-semibold text-slate-700 mb-1">
              อายุผู้ก่อเหตุ (ปี)
              <span v-if="isTargetUnder18" class="ml-1 px-2 py-0.5 rounded-full text-[10px] font-bold bg-teal-100 text-teal-800 border border-teal-200">
                &lt; 18 ปี → ส.เด็กอีสาน
              </span>
            </label>
            <input
              v-model.number="formData.perpetrator_age"
              type="number"
              min="0"
              max="120"
              :disabled="isMhcSectionDisabled"
              placeholder="ระบุอายุ (ถ้าทราบ)"
              class="w-full px-3.5 py-2 border rounded-lg text-sm"
              :class="mhcInputClass"
            />
          </div>
        </div>
      </div>

      <!-- =============================================================== -->
      <!-- ข้อ 1 - 3: วันเวลา, สถานที่, รายงานข้อเท็จจริง -->
      <!-- =============================================================== -->
      <div class="bg-white rounded-xl border border-slate-200 p-6 shadow-sm space-y-4">
        <div class="flex items-center justify-between border-b pb-2">
          <h4 class="font-bold text-sky-700 text-base flex items-center gap-2">
            <Calendar class="w-5 h-5" />
            <span>ข้อ 1 – 3. วันเวลา สถานที่เกิดเหตุ และรายงานข้อเท็จจริง</span>
          </h4>
          <span v-if="isPsychHospital" class="text-xs px-2.5 py-1 rounded-full bg-slate-100 text-slate-600 font-semibold border border-slate-200 flex items-center gap-1">
            <Lock class="w-3 h-3" /> อ่านอย่างเดียว
          </span>
        </div>

        <div class="grid grid-cols-1 md:grid-cols-12 gap-4">
          <div class="md:col-span-6">
            <ThaiDatePicker
              v-model="formData.incident_date"
              label="1. วันที่เกิดเหตุ (ปฏิทินไทย พ.ศ.)"
              :required="!isPsychHospital"
              :disabled="isMhcSectionDisabled"
            />
          </div>
          <div class="md:col-span-6">
            <label class="block text-sm font-semibold text-slate-700 mb-1">เวลาที่เกิดเหตุ (น.)</label>
            <input v-model="formData.incident_time" type="time" :disabled="isMhcSectionDisabled" class="w-full px-3.5 py-2 border rounded-lg text-sm" :class="mhcInputClass" />
          </div>
          <div class="md:col-span-12">
            <label class="block text-sm font-semibold text-slate-700 mb-1">2. สถานที่เกิดเหตุ</label>
            <textarea v-model="formData.incident_location" rows="2" :disabled="isMhcSectionDisabled" placeholder="บ้านเลขที่ หมู่บ้าน ตำบล อำเภอ จังหวัด และสถานที่สำคัญใกล้เคียง" class="w-full px-3.5 py-2 border rounded-lg text-sm" :class="mhcInputClass"></textarea>
          </div>
          <div class="md:col-span-12">
            <label class="block text-sm font-semibold text-slate-700 mb-1">3. รายงานข้อเท็จจริง</label>
            <textarea v-model="formData.investigation_report" rows="4" :disabled="isMhcSectionDisabled" placeholder="บรรยายลำดับเหตุการณ์ พฤติการณ์ อาวุธที่ใช้ และการเข้าระงับเหตุของเจ้าหน้าที่" class="w-full px-3.5 py-2 border rounded-lg text-sm" :class="mhcInputClass"></textarea>
          </div>
        </div>
      </div>

      <!-- =============================================================== -->
      <!-- ข้อ 4: ตรวจสอบข้อเท็จจริง (STEP 2: รพ.จิตเวชขอนแก่นราชนครินทร์) -->
      <!-- =============================================================== -->
      <div
        class="bg-white rounded-2xl border-2 p-6 shadow-sm space-y-5 transition-all"
        :class="isPsychHospital ? 'border-purple-400 ring-2 ring-purple-100' : 'border-slate-200'"
      >
        <div class="flex flex-col sm:flex-row sm:items-center justify-between pb-3 border-b border-slate-100 gap-2">
          <div class="flex items-center gap-2.5">
            <div class="w-8 h-8 rounded-xl bg-purple-100 text-purple-700 flex items-center justify-center">
              <Activity class="w-4 h-4" />
            </div>
            <div>
              <h4 class="font-extrabold text-slate-900 text-base flex flex-wrap items-center gap-2">
                <span>4. ตรวจสอบข้อเท็จจริง (รายละเอียดผู้ก่อเหตุ)</span>
                <span
                  class="text-xs px-2.5 py-0.5 rounded-full font-bold border"
                  :class="isTargetUnder18 ? 'bg-teal-100 text-teal-800 border-teal-200' : 'bg-purple-100 text-purple-800 border-purple-200'"
                >
                  {{ isTargetUnder18 ? 'Step 2: ส.เด็กอีสาน (< 18 ปี)' : 'Step 2: รพ.จิตเวชขอนแก่นราชนครินทร์' }}
                </span>
              </h4>
              <p class="text-xs text-slate-500">คำชี้แจง: โปรดเลือกข้อมูลที่ตรวจสอบพบ <strong>เพียง 1 ข้อ</strong> พร้อมทั้งระบุรายละเอียดที่เกี่ยวข้องให้ครบถ้วน</p>
            </div>
          </div>
        </div>

        <!-- Group A: เคยมีประวัติ -->
        <div class="border border-slate-200 rounded-xl overflow-hidden">
          <div class="bg-sky-50 px-4 py-2.5 font-bold text-xs sm:text-sm text-sky-900 border-b border-slate-200">
            กลุ่ม ก. เคยมีประวัติการรักษาหรือการใช้สารเสพติดมาก่อน
          </div>

          <div class="divide-y divide-slate-200">
            <!-- Option 1: psych_only -->
            <div class="p-4" :class="formData.perp_history_type === 'psych_only' ? 'bg-purple-50/40' : ''">
              <label class="flex items-start gap-3 cursor-pointer">
                <input type="radio" value="psych_only" v-model="formData.perp_history_type" :disabled="isPsychSectionDisabled" class="mt-1 w-4 h-4 text-purple-600 focus:ring-purple-500" />
                <div>
                  <span class="font-bold text-sm text-slate-900">1) เคยมีประวัติได้รับการวินิจฉัยโรคจิตเวช (ได้รับ F00–F99 ยกเว้น F10–F19)</span>
                </div>
              </label>

              <div v-if="formData.perp_history_type === 'psych_only'" class="mt-3 ml-7 grid grid-cols-1 md:grid-cols-2 gap-3 p-3.5 bg-white rounded-xl border border-purple-200">
                <div>
                  <label class="block text-xs font-semibold text-slate-700 mb-1">สถานพยาบาล/หน่วยงาน</label>
                  <input v-model="formData.psych_hospital_name" :disabled="isPsychSectionDisabled" type="text" placeholder="ระบุชื่อโรงพยาบาล/หน่วยงาน" class="w-full px-3 py-1.5 border rounded-lg text-xs" :class="psychInputClass" />
                </div>
                <div>
                  <label class="block text-xs font-semibold text-slate-700 mb-1">รหัสวินิจฉัยโรค</label>
                  <input v-model="formData.psych_diagnosis_code" :disabled="isPsychSectionDisabled" type="text" placeholder="เช่น F20.0, F31.9" class="w-full px-3 py-1.5 border rounded-lg text-xs" :class="psychInputClass" />
                </div>
                <div>
                  <label class="block text-xs font-semibold text-slate-700 mb-1.5">สถานะการรักษา</label>
                  <div class="flex flex-wrap gap-4 text-xs">
                    <label class="inline-flex items-center gap-1.5 cursor-pointer">
                      <input type="radio" value="continuous" v-model="formData.psych_treatment_status" :disabled="isPsychSectionDisabled" class="text-purple-600" />
                      <span>รักษาต่อเนื่อง</span>
                    </label>
                    <label class="inline-flex items-center gap-1.5 cursor-pointer">
                      <input type="radio" value="discontinued" v-model="formData.psych_treatment_status" :disabled="isPsychSectionDisabled" class="text-purple-600" />
                      <span>ขาดยา/ไม่มาตามนัด</span>
                    </label>
                  </div>
                </div>
                <div>
                  <label class="block text-xs font-semibold text-slate-700 mb-1.5">ผลการประเมิน (SMI-V)</label>
                  <div class="flex flex-wrap gap-3 text-xs">
                    <label class="inline-flex items-center gap-1"><input type="checkbox" v-model="formData.psych_history_smiv_v1" :disabled="isPsychSectionDisabled" class="rounded text-purple-600" /> V1</label>
                    <label class="inline-flex items-center gap-1"><input type="checkbox" v-model="formData.psych_history_smiv_v2" :disabled="isPsychSectionDisabled" class="rounded text-purple-600" /> V2</label>
                    <label class="inline-flex items-center gap-1"><input type="checkbox" v-model="formData.psych_history_smiv_v3" :disabled="isPsychSectionDisabled" class="rounded text-purple-600" /> V3</label>
                    <label class="inline-flex items-center gap-1"><input type="checkbox" v-model="formData.psych_history_smiv_v4" :disabled="isPsychSectionDisabled" class="rounded text-purple-600" /> V4</label>
                  </div>
                </div>
              </div>
            </div>

            <!-- Option 2: psych_and_substance -->
            <div class="p-4" :class="formData.perp_history_type === 'psych_and_substance' ? 'bg-purple-50/40' : ''">
              <label class="flex items-start gap-3 cursor-pointer">
                <input type="radio" value="psych_and_substance" v-model="formData.perp_history_type" :disabled="isPsychSectionDisabled" class="mt-1 w-4 h-4 text-purple-600 focus:ring-purple-500" />
                <div>
                  <span class="font-bold text-sm text-slate-900">2) เคยมีประวัติได้รับการวินิจฉัยโรคจิตเวช และมีประวัติใช้สารเสพติดร่วมด้วย</span>
                </div>
              </label>

              <div v-if="formData.perp_history_type === 'psych_and_substance'" class="mt-3 ml-7 space-y-3 p-3.5 bg-white rounded-xl border border-purple-200">
                <div>
                  <label class="block text-xs font-bold text-slate-700 mb-1.5">การวินิจฉัยความผิดปกติจากการใช้สารเสพติด</label>
                  <div class="flex flex-wrap gap-4 text-xs">
                    <label class="inline-flex items-center gap-1.5 cursor-pointer">
                      <input type="radio" value="has_f10_f19" v-model="formData.psych_substance_f10_f19" :disabled="isPsychSectionDisabled" class="text-purple-600" />
                      <span>ได้รับรหัสวินิจฉัย F10–F19</span>
                    </label>
                    <label class="inline-flex items-center gap-1.5 cursor-pointer">
                      <input type="radio" value="no_f10_f19" v-model="formData.psych_substance_f10_f19" :disabled="isPsychSectionDisabled" class="text-purple-600" />
                      <span>ไม่ได้รับรหัสวินิจฉัย F10–F19</span>
                    </label>
                  </div>
                </div>

                <div class="grid grid-cols-1 md:grid-cols-2 gap-3">
                  <div>
                    <label class="block text-xs font-semibold text-slate-700 mb-1">สถานพยาบาล/หน่วยงาน</label>
                    <input v-model="formData.psych_hospital_name" :disabled="isPsychSectionDisabled" type="text" placeholder="ระบุชื่อโรงพยาบาล/หน่วยงาน" class="w-full px-3 py-1.5 border rounded-lg text-xs" :class="psychInputClass" />
                  </div>
                  <div>
                    <label class="block text-xs font-semibold text-slate-700 mb-1">รหัสวินิจฉัยโรค</label>
                    <input v-model="formData.psych_diagnosis_code" :disabled="isPsychSectionDisabled" type="text" placeholder="เช่น F20.0, F15.5" class="w-full px-3 py-1.5 border rounded-lg text-xs" :class="psychInputClass" />
                  </div>
                </div>

                <div>
                  <label class="block text-xs font-semibold text-slate-700 mb-1.5">สถานะการรักษา</label>
                  <div class="flex flex-wrap gap-4 text-xs">
                    <label class="inline-flex items-center gap-1.5 cursor-pointer">
                      <input type="radio" value="continuous" v-model="formData.psych_treatment_status" :disabled="isPsychSectionDisabled" class="text-purple-600" />
                      <span>รักษาต่อเนื่อง</span>
                    </label>
                    <label class="inline-flex items-center gap-1.5 cursor-pointer">
                      <input type="radio" value="discontinued" v-model="formData.psych_treatment_status" :disabled="isPsychSectionDisabled" class="text-purple-600" />
                      <span>ขาดยา/ไม่มาตามนัด</span>
                    </label>
                  </div>
                </div>

                <div>
                  <label class="block text-xs font-bold text-slate-700 mb-1.5">ประเภทสารเสพติด (เลือกได้มากกว่า 1 ข้อ)</label>
                  <div class="flex flex-wrap items-center gap-3 text-xs">
                    <label v-for="opt in SUBSTANCE_OPTIONS" :key="opt.value" class="inline-flex items-center gap-1.5 cursor-pointer">
                      <input type="checkbox" :value="opt.value" v-model="formData.psych_substance_types" :disabled="isPsychSectionDisabled" class="rounded text-purple-600" />
                      <span>{{ opt.label }}</span>
                    </label>
                    <input
                      v-if="formData.psych_substance_types.includes('other')"
                      v-model="formData.psych_substance_other"
                      :disabled="isPsychSectionDisabled"
                      type="text"
                      placeholder="ระบุสารเสพติดอื่น ๆ"
                      class="px-2.5 py-1 border rounded-lg text-xs w-48"
                      :class="psychInputClass"
                    />
                  </div>
                </div>

                <div>
                  <label class="block text-xs font-semibold text-slate-700 mb-1.5">ผลการประเมิน (SMI-V)</label>
                  <div class="flex flex-wrap gap-3 text-xs">
                    <label class="inline-flex items-center gap-1"><input type="checkbox" v-model="formData.psych_history_smiv_v1" :disabled="isPsychSectionDisabled" class="rounded text-purple-600" /> V1</label>
                    <label class="inline-flex items-center gap-1"><input type="checkbox" v-model="formData.psych_history_smiv_v2" :disabled="isPsychSectionDisabled" class="rounded text-purple-600" /> V2</label>
                    <label class="inline-flex items-center gap-1"><input type="checkbox" v-model="formData.psych_history_smiv_v3" :disabled="isPsychSectionDisabled" class="rounded text-purple-600" /> V3</label>
                    <label class="inline-flex items-center gap-1"><input type="checkbox" v-model="formData.psych_history_smiv_v4" :disabled="isPsychSectionDisabled" class="rounded text-purple-600" /> V4</label>
                  </div>
                </div>
              </div>
            </div>

            <!-- Option 3: substance_only -->
            <div class="p-4" :class="formData.perp_history_type === 'substance_only' ? 'bg-purple-50/40' : ''">
              <label class="flex items-start gap-3 cursor-pointer">
                <input type="radio" value="substance_only" v-model="formData.perp_history_type" :disabled="isPsychSectionDisabled" class="mt-1 w-4 h-4 text-purple-600 focus:ring-purple-500" />
                <div>
                  <span class="font-bold text-sm text-slate-900">3) เคยมีประวัติการใช้ยา/สารเสพติด</span>
                </div>
              </label>
              <div v-if="formData.perp_history_type === 'substance_only'" class="mt-3 ml-7 p-3 bg-white rounded-xl border border-purple-200">
                <label class="block text-xs font-semibold text-slate-700 mb-1">สถานพยาบาล/หน่วยงาน</label>
                <input v-model="formData.psych_hospital_name" :disabled="isPsychSectionDisabled" type="text" placeholder="ระบุชื่อสถานพยาบาล/หน่วยงานที่เคยบำบัด" class="w-full px-3 py-1.5 border rounded-lg text-xs" :class="psychInputClass" />
              </div>
            </div>
          </div>

          <!-- Group B: ไม่เคยมีประวัติ -->
          <div class="bg-sky-50 px-4 py-2.5 font-bold text-xs sm:text-sm text-sky-900 border-y border-slate-200">
            กลุ่ม ข. ไม่เคยมีประวัติการรักษาหรือการใช้สารเสพติดมาก่อน หรือไม่พบประวัติจากการตรวจสอบ
          </div>
          <div class="p-4 space-y-3">
            <div class="flex flex-wrap gap-6">
              <label class="inline-flex items-center gap-2 cursor-pointer text-sm font-semibold text-slate-800">
                <input type="radio" value="new_substance_user" v-model="formData.perp_history_type" :disabled="isPsychSectionDisabled" class="w-4 h-4 text-purple-600" />
                <span>4) ผู้ใช้ยา/สารเสพติดรายใหม่</span>
              </label>
              <label class="inline-flex items-center gap-2 cursor-pointer text-sm font-semibold text-slate-800">
                <input type="radio" value="no_history" v-model="formData.perp_history_type" :disabled="isPsychSectionDisabled" class="w-4 h-4 text-purple-600" />
                <span>5) ไม่พบประวัติการเจ็บป่วยทางจิตเวชและการใช้สารเสพติด</span>
              </label>
            </div>
            <div class="space-y-2">
              <label class="inline-flex items-center gap-2 cursor-pointer text-sm font-semibold text-slate-800">
                <input type="radio" value="insufficient_info" v-model="formData.perp_history_type" :disabled="isPsychSectionDisabled" class="w-4 h-4 text-purple-600" />
                <span>6) ข้อมูลไม่เพียงพอต่อการตรวจสอบ</span>
              </label>
              <div v-if="formData.perp_history_type === 'insufficient_info'" class="ml-6">
                <input v-model="formData.psych_insufficient_reason" :disabled="isPsychSectionDisabled" type="text" placeholder="ระบุเหตุผลเนื่องจาก..." class="w-full px-3 py-1.5 border rounded-lg text-xs" :class="psychInputClass" />
              </div>
            </div>
          </div>
        </div>

        <!-- Step 2 Endorsement Card -->
        <div class="bg-gradient-to-br from-purple-50/80 via-white to-indigo-50/80 border border-purple-200 rounded-xl p-4 space-y-4">
          <div class="flex flex-col sm:flex-row sm:items-center justify-between border-b border-purple-100 pb-2 gap-2">
            <div class="flex items-center gap-2">
              <ShieldCheck class="w-4 h-4 text-purple-700" />
              <span class="text-xs font-bold text-purple-950 uppercase">การรับรองผลการตรวจสอบโดย โรงพยาบาลจิตเวชขอนแก่นราชนครินทร์</span>
            </div>
            <div class="flex flex-wrap items-center gap-2">
              <div v-if="(isStep2Authorized || isAdmin) && !isFormReadOnly" class="flex items-center gap-1.5 bg-slate-100 p-1 rounded-xl">
                <button
                  type="button"
                  @click="formData.verification_status = 'verified'"
                  class="px-3 py-1.5 rounded-lg text-xs font-bold transition-all"
                  :class="formData.verification_status === 'verified' ? 'bg-emerald-600 text-white shadow-sm' : 'text-slate-600'"
                >
                  🟢 รับรองผลแล้ว
                </button>
                <button
                  type="button"
                  @click="formData.verification_status = 'pending'"
                  class="px-3 py-1.5 rounded-lg text-xs font-bold transition-all"
                  :class="formData.verification_status === 'pending' ? 'bg-amber-500 text-white shadow-sm' : 'text-slate-600'"
                >
                  🟡 รอข้อมูลเพิ่ม
                </button>
              </div>
              <span
                v-else
                class="text-xs font-extrabold px-2.5 py-0.5 rounded-full"
                :class="formData.verification_status === 'verified' ? 'bg-emerald-100 text-emerald-800' : 'bg-amber-100 text-amber-800'"
              >
                {{ formData.verification_status === 'verified' ? '🟢 ตรวจสอบและรับรองแล้ว' : '🟡 รอการตรวจสอบ' }}
              </span>
            </div>
          </div>

          <div class="grid grid-cols-1 md:grid-cols-3 gap-3">
            <div>
              <label class="block text-xs font-semibold text-slate-700 mb-1">ชื่อผู้ตรวจสอบ / รับรอง</label>
              <input v-model="formData.verified_by_name" :disabled="isPsychSectionDisabled" type="text" class="w-full px-3 py-1.5 border rounded-lg text-xs" :class="psychInputClass" />
            </div>
            <div>
              <label class="block text-xs font-semibold text-slate-700 mb-1">ตำแหน่ง</label>
              <input v-model="formData.verified_by_position" :disabled="isPsychSectionDisabled" type="text" class="w-full px-3 py-1.5 border rounded-lg text-xs" :class="psychInputClass" />
            </div>
            <div>
              <label class="block text-xs font-semibold text-slate-700 mb-1">หมายเหตุการตรวจสอบ</label>
              <input v-model="formData.verification_notes" :disabled="isPsychSectionDisabled" type="text" class="w-full px-3 py-1.5 border rounded-lg text-xs" :class="psychInputClass" />
            </div>
          </div>
        </div>
      </div>

      <!-- =============================================================== -->
      <!-- ข้อ 5: ปัจจัยเกี่ยวข้องที่กระตุ้นต่อการก่อเหตุความรุนแรง (Step 2) -->
      <!-- =============================================================== -->
      <div
        class="bg-white rounded-xl border-2 p-6 shadow-sm space-y-3 transition-all"
        :class="isStep2Authorized ? (isChildPsych ? 'border-teal-300' : 'border-purple-300') : 'border-slate-200'"
      >
        <div class="flex flex-wrap items-center justify-between border-b pb-2 gap-2">
          <h4 class="font-bold text-purple-800 text-base flex flex-wrap items-center gap-2">
            <span>5. ปัจจัยเกี่ยวข้องที่กระตุ้นต่อการก่อเหตุความรุนแรง (เลือกได้มากกว่า 1 ข้อ)</span>
            <span class="text-xs px-2 py-0.5 rounded-full font-bold bg-purple-100 text-purple-800 border border-purple-200">
              Step 2: {{ isTargetUnder18 ? 'ส.เด็กอีสาน' : 'รพ.จิตเวชขอนแก่นฯ' }}
            </span>
          </h4>
          <span v-if="isPsychSectionDisabled" class="text-xs px-2.5 py-1 rounded-full bg-slate-100 text-slate-600 font-semibold border border-slate-200"><Lock class="w-3 h-3 inline mr-1" />อ่านอย่างเดียว</span>
        </div>
        <div class="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 gap-2.5 text-sm">
          <label v-for="opt in TRIGGER_OPTIONS" :key="opt.value" class="flex items-center gap-2 p-2.5 rounded-lg border border-slate-200 hover:bg-slate-50" :class="isPsychSectionDisabled ? 'cursor-not-allowed opacity-75' : 'cursor-pointer'">
            <input type="checkbox" :value="opt.value" v-model="formData.trigger_factors" :disabled="isPsychSectionDisabled" class="rounded text-purple-600 w-4 h-4" />
            <span class="text-slate-800">{{ opt.label }}</span>
          </label>
        </div>
        <div v-if="formData.trigger_factors.includes('other')" class="pt-1">
          <input v-model="formData.trigger_factors_other" :disabled="isPsychSectionDisabled" type="text" placeholder="ระบุปัจจัยอื่น ๆ..." class="w-full px-3.5 py-2 border rounded-lg text-sm" :class="psychInputClass" />
        </div>
      </div>

      <!-- =============================================================== -->
      <!-- ข้อ 6: 5 สัญญาณเตือน (Step 2) -->
      <!-- =============================================================== -->
      <div
        class="bg-white rounded-xl border-2 p-6 shadow-sm space-y-3 transition-all"
        :class="isStep2Authorized ? (isChildPsych ? 'border-teal-300' : 'border-purple-300') : 'border-slate-200'"
      >
        <div class="flex flex-wrap items-center justify-between border-b pb-2 gap-2">
          <h4 class="font-bold text-purple-800 text-base flex flex-wrap items-center gap-2">
            <span>6. 5 สัญญาณเตือน (เลือกได้มากกว่า 1 ข้อ)</span>
            <span class="text-xs px-2 py-0.5 rounded-full font-bold bg-purple-100 text-purple-800 border border-purple-200">
              Step 2: {{ isTargetUnder18 ? 'ส.เด็กอีสาน' : 'รพ.จิตเวชขอนแก่นฯ' }}
            </span>
          </h4>
          <span v-if="isPsychSectionDisabled" class="text-xs px-2.5 py-1 rounded-full bg-slate-100 text-slate-600 font-semibold border border-slate-200"><Lock class="w-3 h-3 inline mr-1" />อ่านอย่างเดียว</span>
        </div>
        <div class="grid grid-cols-2 sm:grid-cols-3 gap-2.5 text-sm">
          <label v-for="opt in WARNING_SIGN_OPTIONS" :key="opt.value" class="flex items-center gap-2 p-2.5 rounded-lg border border-slate-200 hover:bg-slate-50" :class="isPsychSectionDisabled ? 'cursor-not-allowed opacity-75' : 'cursor-pointer'">
            <input type="checkbox" :value="opt.value" v-model="formData.warning_signs" :disabled="isPsychSectionDisabled" class="rounded text-purple-600 w-4 h-4" />
            <span class="text-slate-800">{{ opt.label }}</span>
          </label>
        </div>
      </div>

      <!-- =============================================================== -->
      <!-- ข้อ 7: การช่วยเหลือที่ดำเนินการแล้ว (ผู้ก่อเหตุ - Step 2) -->
      <!-- =============================================================== -->
      <div
        class="bg-white rounded-xl border-2 p-6 shadow-sm space-y-4 transition-all"
        :class="isStep2Authorized ? (isChildPsych ? 'border-teal-300' : 'border-purple-300') : 'border-slate-200'"
      >
        <div class="flex flex-wrap items-center justify-between border-b pb-2 gap-2">
          <h4 class="font-bold text-purple-800 text-base flex flex-wrap items-center gap-2">
            <span>7. การช่วยเหลือที่ดำเนินการแล้ว (ผู้ก่อเหตุจากเหตุการณ์ครั้งนี้)</span>
            <span class="text-xs px-2 py-0.5 rounded-full font-bold bg-purple-100 text-purple-800 border border-purple-200">
              Step 2: {{ isTargetUnder18 ? 'ส.เด็กอีสาน' : 'รพ.จิตเวชขอนแก่นฯ' }}
            </span>
          </h4>
          <span v-if="isPsychSectionDisabled" class="text-xs px-2.5 py-1 rounded-full bg-slate-100 text-slate-600 font-semibold border border-slate-200"><Lock class="w-3 h-3 inline mr-1" />อ่านอย่างเดียว</span>
        </div>

        <div class="space-y-4">
          <!-- กรณีสามารถให้การช่วยเหลือได้ -->
          <div class="p-4 rounded-xl border border-slate-200 bg-slate-50/50 space-y-3">
            <label class="flex items-center gap-2 font-bold text-sm text-slate-900" :class="isPsychSectionDisabled ? 'cursor-not-allowed opacity-75' : 'cursor-pointer'">
              <input type="radio" value="can_assist" v-model="formData.perp_assist_status" :disabled="isPsychSectionDisabled" class="w-4 h-4 text-purple-600" />
              <span>กรณีสามารถให้การช่วยเหลือได้</span>
            </label>

            <div v-if="formData.perp_assist_status === 'can_assist'" class="ml-6 space-y-3 pt-2 border-t border-slate-200">
              <label class="flex items-center gap-2 text-sm font-semibold text-slate-800" :class="isPsychSectionDisabled ? 'cursor-not-allowed opacity-75' : 'cursor-pointer'">
                <input type="checkbox" v-model="formData.perp_assist_treatment" :disabled="isPsychSectionDisabled" class="rounded text-purple-600 w-4 h-4" />
                <span>เข้าสู่กระบวนการบำบัดรักษา</span>
              </label>

              <div v-if="formData.perp_assist_treatment" class="ml-6 grid grid-cols-1 md:grid-cols-2 gap-3 p-3 bg-white rounded-lg border border-slate-200">
                <div>
                  <label class="block text-xs font-semibold text-slate-700 mb-1">สถานพยาบาล/หน่วยงาน</label>
                  <input v-model="formData.perp_assist_hospital" :disabled="isPsychSectionDisabled" type="text" placeholder="ระบุชื่อสถานพยาบาล" class="w-full px-3 py-1.5 border rounded-lg text-xs" :class="psychInputClass" />
                </div>
                <div>
                  <label class="block text-xs font-semibold text-slate-700 mb-1">รหัสวินิจฉัยโรคจากการรักษาครั้งนี้</label>
                  <input v-model="formData.perp_assist_diagnosis" :disabled="isPsychSectionDisabled" type="text" placeholder="เช่น F20.0" class="w-full px-3 py-1.5 border rounded-lg text-xs" :class="psychInputClass" />
                </div>
                <div class="md:col-span-2">
                  <label class="block text-xs font-semibold text-slate-700 mb-1.5">ผลการประเมิน (SMI-V)</label>
                  <div class="flex flex-wrap gap-4 text-xs">
                    <label class="inline-flex items-center gap-1.5"><input type="checkbox" v-model="formData.perp_assist_smiv_v1" :disabled="isPsychSectionDisabled" class="rounded text-purple-600" /> V1</label>
                    <label class="inline-flex items-center gap-1.5"><input type="checkbox" v-model="formData.perp_assist_smiv_v2" :disabled="isPsychSectionDisabled" class="rounded text-purple-600" /> V2</label>
                    <label class="inline-flex items-center gap-1.5"><input type="checkbox" v-model="formData.perp_assist_smiv_v3" :disabled="isPsychSectionDisabled" class="rounded text-purple-600" /> V3</label>
                    <label class="inline-flex items-center gap-1.5"><input type="checkbox" v-model="formData.perp_assist_smiv_v4" :disabled="isPsychSectionDisabled" class="rounded text-purple-600" /> V4</label>
                  </div>
                </div>
              </div>

              <div class="space-y-2">
                <label class="flex items-center gap-2 text-sm font-semibold text-slate-800" :class="isPsychSectionDisabled ? 'cursor-not-allowed opacity-75' : 'cursor-pointer'">
                  <input type="checkbox" v-model="formData.perp_assist_other" :disabled="isPsychSectionDisabled" class="rounded text-purple-600 w-4 h-4" />
                  <span>การช่วยเหลืออื่น ๆ</span>
                </label>
                <input v-if="formData.perp_assist_other" v-model="formData.perp_assist_other_detail" :disabled="isPsychSectionDisabled" type="text" placeholder="ระบุการช่วยเหลืออื่น ๆ..." class="ml-6 w-full max-w-xl px-3 py-1.5 border rounded-lg text-xs" :class="psychInputClass" />
              </div>
            </div>
          </div>

          <!-- กรณีไม่สามารถให้การช่วยเหลือได้ -->
          <div class="p-4 rounded-xl border border-slate-200 bg-slate-50/50 space-y-3">
            <label class="flex items-center gap-2 font-bold text-sm text-slate-900" :class="isPsychSectionDisabled ? 'cursor-not-allowed opacity-75' : 'cursor-pointer'">
              <input type="radio" value="cannot_assist" v-model="formData.perp_assist_status" :disabled="isPsychSectionDisabled" class="w-4 h-4 text-purple-600" />
              <span>กรณีไม่สามารถให้การช่วยเหลือได้</span>
            </label>
            <div v-if="formData.perp_assist_status === 'cannot_assist'" class="ml-6 flex flex-wrap gap-4 pt-2 border-t border-slate-200 text-sm">
              <label v-for="opt in CANNOT_ASSIST_OPTIONS" :key="opt.value" class="inline-flex items-center gap-2" :class="isPsychSectionDisabled ? 'cursor-not-allowed opacity-75' : 'cursor-pointer'">
                <input type="checkbox" :value="opt.value" v-model="formData.perp_cannot_assist_reasons" :disabled="isPsychSectionDisabled" class="rounded text-purple-600 w-4 h-4" />
                <span>{{ opt.label }}</span>
              </label>
            </div>
          </div>
        </div>
      </div>

      <!-- =============================================================== -->
      <!-- ข้อ 8: แผนการติดตามดูแลและดำเนินงานต่อเนื่อง (Step 2) -->
      <!-- =============================================================== -->
      <div
        class="bg-white rounded-xl border-2 p-6 shadow-sm space-y-3 transition-all"
        :class="isStep2Authorized ? (isChildPsych ? 'border-teal-300' : 'border-purple-300') : 'border-slate-200'"
      >
        <div class="flex flex-wrap items-center justify-between border-b pb-2 gap-2">
          <h4 class="font-bold text-purple-800 text-base flex flex-wrap items-center gap-2">
            <span>8. แผนการติดตามดูแลและดำเนินงานต่อเนื่อง (ผู้ก่อเหตุ — เลือกได้มากกว่า 1 ข้อ)</span>
            <span class="text-xs px-2 py-0.5 rounded-full font-bold bg-purple-100 text-purple-800 border border-purple-200">
              Step 2: {{ isTargetUnder18 ? 'ส.เด็กอีสาน' : 'รพ.จิตเวชขอนแก่นฯ' }}
            </span>
          </h4>
          <span v-if="isPsychSectionDisabled" class="text-xs px-2.5 py-1 rounded-full bg-slate-100 text-slate-600 font-semibold border border-slate-200"><Lock class="w-3 h-3 inline mr-1" />อ่านอย่างเดียว</span>
        </div>
        <div class="space-y-2.5 text-sm">
          <label v-for="opt in FOLLOWUP_OPTIONS" :key="opt.value" class="flex items-start gap-2.5 p-2.5 rounded-lg border border-slate-200 hover:bg-slate-50" :class="isPsychSectionDisabled ? 'cursor-not-allowed opacity-75' : 'cursor-pointer'">
            <input type="checkbox" :value="opt.value" v-model="formData.followup_plans" :disabled="isPsychSectionDisabled" class="mt-0.5 rounded text-purple-600 w-4 h-4" />
            <span class="text-slate-800">{{ opt.label }}</span>
          </label>
        </div>
        <div v-if="formData.followup_plans.includes('other')">
          <input v-model="formData.followup_plans_other" :disabled="isPsychSectionDisabled" type="text" placeholder="ระบุแผนการช่วยเหลืออื่น ๆ..." class="w-full px-3.5 py-2 border rounded-lg text-sm" :class="psychInputClass" />
        </div>
      </div>

      <!-- =============================================================== -->
      <!-- ข้อ 9: ผลกระทบจากสถานการณ์ (ตาราง 4 กลุ่ม x 8 คอลัมน์) -->
      <!-- =============================================================== -->
      <div class="bg-white rounded-xl border border-slate-200 p-6 shadow-sm space-y-4">
        <div class="flex flex-col sm:flex-row sm:items-center justify-between border-b pb-2 gap-2">
          <h4 class="font-bold text-sky-700 text-base flex items-center gap-2">
            <Users class="w-5 h-5" />
            <span>9. ผลกระทบจากสถานการณ์</span>
          </h4>
          <div class="flex items-center gap-4 text-sm">
            <label class="inline-flex items-center gap-1.5 cursor-pointer">
              <input type="radio" :value="false" v-model="formData.has_impact" :disabled="isMhcSectionDisabled" class="text-sky-600" />
              <span>ไม่มี</span>
            </label>
            <label class="inline-flex items-center gap-1.5 cursor-pointer">
              <input type="radio" :value="true" v-model="formData.has_impact" :disabled="isMhcSectionDisabled" class="text-sky-600" />
              <span class="font-bold text-sky-700">มี (โปรดระบุจำนวนผู้ได้รับผลกระทบ)</span>
            </label>
          </div>
        </div>

        <div v-if="formData.has_impact" class="space-y-3">
          <div class="overflow-x-auto border border-slate-200 rounded-xl">
            <table class="w-full text-xs text-center border-collapse">
              <thead class="bg-slate-100 text-slate-700 font-bold border-b border-slate-200">
                <tr>
                  <th class="p-2.5 text-left min-w-[180px]">ผลกระทบ (กลุ่มบุคคล)</th>
                  <th class="p-2.5 w-20 text-rose-700">เสียชีวิต</th>
                  <th class="p-2.5 w-20 text-amber-700">บาดเจ็บ</th>
                  <th class="p-2.5 w-20">รักษารพ.</th>
                  <th class="p-2.5 w-20">Observe</th>
                  <th class="p-2.5 w-20">D/C</th>
                  <th class="p-2.5 w-20">Admit</th>
                  <th class="p-2.5 w-20">Refer</th>
                  <th class="p-2.5 w-20 bg-slate-200/70">รวม</th>
                </tr>
              </thead>
              <tbody class="divide-y divide-slate-200">
                <tr v-for="grp in IMPACT_GROUPS" :key="grp.key" class="hover:bg-slate-50/50">
                  <td class="p-2.5 text-left font-bold text-slate-800">{{ grp.label }}</td>
                  <td v-for="col in IMPACT_COLS" :key="col" class="p-1.5">
                    <input
                      v-model.number="formData.impact_matrix[grp.key][col]"
                      @input="recalcRowTotal(grp.key)"
                      type="number"
                      min="0"
                      :disabled="isMhcSectionDisabled"
                      class="w-16 px-2 py-1 text-center border rounded-md text-xs font-semibold"
                      :class="mhcInputClass"
                    />
                  </td>
                  <td class="p-2 font-black text-slate-900 bg-slate-50">
                    {{ formData.impact_matrix[grp.key].total }}
                  </td>
                </tr>
                <tr class="bg-sky-50/70 font-black text-slate-900 border-t-2 border-slate-300">
                  <td class="p-2.5 text-left">รวมทั้งหมด</td>
                  <td v-for="col in IMPACT_COLS" :key="col" class="p-2">{{ impactColTotal(col) }}</td>
                  <td class="p-2 text-indigo-700">{{ impactColTotal('total') }}</td>
                </tr>
              </tbody>
            </table>
          </div>

          <div>
            <label class="block text-xs font-semibold text-slate-700 mb-1">กรณีมีการส่งต่อ (Refer): โปรดระบุชื่อสถานพยาบาลที่รับการส่งต่อ</label>
            <input v-model="formData.impact_refer_hospital" :disabled="isMhcSectionDisabled" type="text" placeholder="ระบุชื่อโรงพยาบาลที่รับการส่งต่อ" class="w-full px-3.5 py-2 border rounded-lg text-sm" :class="mhcInputClass" />
          </div>
        </div>
      </div>

      <!-- =============================================================== -->
      <!-- ข้อ 10: การช่วยเหลือที่ดำเนินการแล้ว (ผู้ได้รับผลกระทบ) -->
      <!-- =============================================================== -->
      <div class="bg-white rounded-xl border border-slate-200 p-6 shadow-sm space-y-3">
        <div class="flex items-center justify-between border-b pb-2">
          <h4 class="font-bold text-sky-700 text-base">10. การช่วยเหลือที่ดำเนินการแล้ว — ผู้ได้รับผลกระทบ (เลือกได้มากกว่า 1 ข้อ)</h4>
          <span v-if="isPsychHospital" class="text-xs px-2.5 py-1 rounded-full bg-slate-100 text-slate-600 font-semibold border border-slate-200"><Lock class="w-3 h-3 inline mr-1" />อ่านอย่างเดียว</span>
        </div>
        <div class="grid grid-cols-1 sm:grid-cols-2 gap-2.5 text-sm">
          <label v-for="opt in AFFECTED_ASSIST_OPTIONS" :key="opt.value" class="flex items-center gap-2 p-2.5 rounded-lg border border-slate-200 hover:bg-slate-50 cursor-pointer">
            <input type="checkbox" :value="opt.value" v-model="formData.affected_assists" :disabled="isMhcSectionDisabled" class="rounded text-sky-600 w-4 h-4" />
            <span class="text-slate-800">{{ opt.label }}</span>
          </label>
        </div>
        <div class="grid grid-cols-1 md:grid-cols-2 gap-3 pt-1">
          <div v-if="formData.affected_assists.includes('other')">
            <label class="block text-xs font-semibold text-slate-700 mb-1">ระบุการช่วยเหลืออื่น ๆ</label>
            <input v-model="formData.affected_assist_other" :disabled="isMhcSectionDisabled" type="text" class="w-full px-3 py-1.5 border rounded-lg text-sm" :class="mhcInputClass" />
          </div>
          <div v-if="formData.affected_assists.includes('cannot_assist')">
            <label class="block text-xs font-semibold text-slate-700 mb-1">กรณีช่วยเหลือไม่ได้เนื่องจาก</label>
            <input v-model="formData.affected_cannot_assist_reason" :disabled="isMhcSectionDisabled" type="text" class="w-full px-3 py-1.5 border rounded-lg text-sm" :class="mhcInputClass" />
          </div>
        </div>
      </div>

      <!-- =============================================================== -->
      <!-- ข้อ 11: หน่วยงานที่ร่วมดำเนินการและประสานงาน -->
      <!-- =============================================================== -->
      <div class="bg-white rounded-xl border border-slate-200 p-6 shadow-sm space-y-3">
        <div class="flex items-center justify-between border-b pb-2">
          <h4 class="font-bold text-sky-700 text-base">11. หน่วยงานที่ร่วมดำเนินการและประสานงาน</h4>
          <span v-if="isPsychHospital" class="text-xs px-2.5 py-1 rounded-full bg-slate-100 text-slate-600 font-semibold border border-slate-200"><Lock class="w-3 h-3 inline mr-1" />อ่านอย่างเดียว</span>
        </div>
        <div class="grid grid-cols-1 md:grid-cols-2 gap-3">
          <div v-for="ag in AGENCY_OPTIONS" :key="ag.key" class="p-3 rounded-xl border border-slate-200 bg-slate-50/40 space-y-2">
            <label class="flex items-center gap-2 font-semibold text-sm text-slate-800 cursor-pointer">
              <input type="checkbox" v-model="formData.coordinating_agencies[ag.key].checked" :disabled="isMhcSectionDisabled" class="rounded text-sky-600 w-4 h-4" />
              <span>{{ ag.label }}</span>
            </label>
            <input
              v-if="formData.coordinating_agencies[ag.key].checked"
              v-model="formData.coordinating_agencies[ag.key].detail"
              :disabled="isMhcSectionDisabled"
              type="text"
              :placeholder="'ระบุรายละเอียด ' + ag.label"
              class="w-full px-3 py-1.5 border rounded-lg text-xs"
              :class="mhcInputClass"
            />
          </div>
        </div>
      </div>

      <!-- =============================================================== -->
      <!-- ท้ายแบบฟอร์ม: ข้อมูลผู้รายงาน -->
      <!-- =============================================================== -->
      <div class="bg-white rounded-xl border border-slate-200 p-6 shadow-sm">
        <div class="flex items-center justify-between border-b pb-2 mb-4">
          <h4 class="font-bold text-sky-700 text-base flex items-center gap-2">
            <User class="w-5 h-5" />
            <span>ข้อมูลผู้รายงาน (ท้ายแบบฟอร์ม)</span>
          </h4>
        </div>
        <div class="grid grid-cols-1 md:grid-cols-3 gap-4">
          <div>
            <label class="block text-sm font-semibold text-slate-700 mb-1">ผู้รายงาน</label>
            <input v-model="formData.reporter_name" type="text" :disabled="isMhcSectionDisabled" placeholder="ชื่อ - สกุล" class="w-full px-3.5 py-2 border rounded-lg text-sm" :class="mhcInputClass" />
          </div>
          <div>
            <label class="block text-sm font-semibold text-slate-700 mb-1">หน่วยงาน</label>
            <input v-model="formData.reporter_agency" type="text" :disabled="isMhcSectionDisabled" placeholder="เช่น ศูนย์สุขภาพจิตที่ 7 ขอนแก่น" class="w-full px-3.5 py-2 border rounded-lg text-sm" :class="mhcInputClass" />
          </div>
          <div>
            <label class="block text-sm font-semibold text-slate-700 mb-1">โทรศัพท์</label>
            <input v-model="formData.reporter_phone" type="text" :disabled="isMhcSectionDisabled" placeholder="เช่น 043-246xxx / 08x-xxx-xxxx" class="w-full px-3.5 py-2 border rounded-lg text-sm" :class="mhcInputClass" />
          </div>
        </div>
      </div>
    </div>

    <!-- TAB 2: LIVE A4 PREVIEW -->
    <div v-show="activeTab === 'preview'" class="bg-slate-200/70 p-6 rounded-2xl">
      <DocumentPreviewA4 :form="formData" :incidentId="incidentId" />
    </div>

    <!-- Single Unified Sticky Bottom Action Bar -->
    <div class="sticky bottom-4 z-30 bg-white/95 backdrop-blur-md border border-slate-200/90 shadow-xl rounded-2xl p-4 flex flex-col sm:flex-row items-center justify-between gap-3">
      <div class="flex items-center gap-2 text-xs text-slate-600">
        <span class="w-2.5 h-2.5 rounded-full" :class="isAdmin ? 'bg-amber-500' : (isChildPsych ? 'bg-teal-600' : (isPsychHospital ? 'bg-purple-600' : (isMHC ? 'bg-sky-600' : 'bg-slate-400')))"></span>
        <span v-if="isAdmin" class="font-medium">สิทธิ์ <strong>ผู้ดูแลระบบ (Admin)</strong>: บันทึกและแก้ไขได้ทั้งหมด (ข้อ 1–11)</span>
        <span v-else-if="isChildPsych" class="font-medium">สิทธิ์ <strong>ส.เด็กอีสาน (Step 2 เคส &lt; 18 ปี)</strong>: {{ isStep2Authorized ? 'ตรวจสอบและรับรองข้อ 4–8' : 'อ่านอย่างเดียว (เคส >= 18 ปี)' }}</span>
        <span v-else-if="isPsychHospital" class="font-medium">สิทธิ์ <strong>รพ.จิตเวชขอนแก่นฯ (Step 2)</strong>: {{ isStep2Authorized ? 'ตรวจสอบและรับรองข้อ 4–8' : 'อ่านอย่างเดียว (เคส < 18 ปี)' }}</span>
        <span v-else-if="isMHC" class="font-medium">สิทธิ์ <strong>ศูนย์สุขภาพจิตที่ 7 (Step 1)</strong>: บันทึกรายงานเหตุการณ์</span>
        <span v-else class="text-slate-500">โหมดผู้เยี่ยมชม (อ่านอย่างเดียว)</span>
      </div>

      <div class="flex items-center gap-3 w-full sm:w-auto justify-end">
        <button type="button" @click="$emit('cancel')" class="px-5 py-2.5 border border-slate-300 text-slate-700 text-sm font-semibold rounded-xl hover:bg-slate-50">
          ยกเลิก
        </button>

        <NuxtLink
          v-if="isFormReadOnly"
          :to="'/login?redirect=' + $route.fullPath"
          class="px-6 py-2.5 text-white text-sm font-bold rounded-xl shadow-md bg-gradient-to-r from-sky-600 via-indigo-600 to-purple-600 flex items-center gap-2"
        >
          <Lock class="w-4 h-4" />
          <span>เข้าสู่ระบบเพื่อแก้ไขข้อมูล</span>
        </NuxtLink>

        <span
          v-else-if="isStep2Verifier && !isStep2Authorized"
          class="px-5 py-2.5 rounded-xl bg-slate-100 text-slate-500 text-xs sm:text-sm font-bold border border-slate-200 flex items-center gap-1.5"
        >
          <Lock class="w-4 h-4" />
          <span>อ่านอย่างเดียว (นอกช่วงอายุรับผิดชอบ)</span>
        </span>

        <button
          v-else
          type="submit"
          :disabled="isSubmitting || isVerifying"
          class="px-6 py-2.5 text-white text-sm font-bold rounded-xl shadow-md transition-all flex items-center gap-2 disabled:opacity-50"
          :class="isChildPsych ? 'bg-gradient-to-r from-teal-600 to-emerald-600 hover:from-teal-700 hover:to-emerald-700' : (isPsychHospital ? 'bg-gradient-to-r from-purple-600 to-indigo-600 hover:from-purple-700 hover:to-indigo-700' : 'bg-sky-600 hover:bg-sky-700')"
        >
          <Save class="w-4 h-4" />
          <span>
            {{ isSubmitting || isVerifying ? 'กำลังบันทึก...' : (isStep2Verifier ? 'บันทึกการตรวจสอบประวัติจิตเวช (Step 2)' : 'บันทึกข้อมูลเหตุการณ์') }}
          </span>
        </button>
      </div>
    </div>
  </form>
</template>

<script setup>
import { ref, reactive, watch, computed } from 'vue'
import {
  Edit3, Eye, Save, Info, Calendar, Users, User, Workflow, Activity, ShieldCheck, Lock, LogIn
} from 'lucide-vue-next'
import DocumentPreviewA4 from '~/components/DocumentPreviewA4.vue'
import ThaiDatePicker from '~/components/ThaiDatePicker.vue'
import { useAuth } from '~/composables/useAuth'

const props = defineProps({
  initialData: { type: Object, default: () => ({}) },
  incidentId: { type: [Number, String], default: null },
  isReadOnly: { type: Boolean, default: false },
  isSubmitting: { type: Boolean, default: false }
})

const emit = defineEmits(['submit', 'cancel', 'verified'])
const { isLoggedIn, isGuest, currentUser, isMHC, isPsychHospital, isChildPsych, isAdmin, isStep2Verifier } = useAuth()
const activeTab = ref('form')
const isVerifying = ref(false)

const isTargetUnder18 = computed(() => {
  const age = formData.perpetrator_age
  return age !== null && age !== undefined && age !== '' && Number(age) < 18
})

const isStep2Authorized = computed(() => isLoggedIn.value && !props.isReadOnly)

const isFormReadOnly = computed(() => props.isReadOnly || isGuest.value || !isLoggedIn.value)
// Unified workflow: all logged-in roles can edit ALL sections (1-11) across all age groups
const isMhcSectionDisabled = computed(() => isFormReadOnly.value)
const isPsychSectionDisabled = computed(() => isFormReadOnly.value)

const mhcInputClass = computed(() =>
  isMhcSectionDisabled.value
    ? 'bg-slate-100 border-slate-200 text-slate-600 cursor-not-allowed'
    : 'bg-white border-slate-300 focus:ring-2 focus:ring-sky-500 focus:border-sky-500'
)

const psychInputClass = computed(() =>
  isPsychSectionDisabled.value
    ? 'bg-slate-100 border-slate-200 text-slate-600 cursor-not-allowed'
    : 'bg-white border-purple-300 focus:ring-2 focus:ring-purple-500 focus:border-purple-500'
)

// Option Constants
const SUBSTANCE_OPTIONS = [
  { value: 'yaba_ice', label: 'ยาบ้า / ไอซ์' },
  { value: 'cannabis', label: 'กัญชา' },
  { value: 'kratom', label: 'กระท่อม' },
  { value: 'other', label: 'อื่น ๆ' }
]

const TRIGGER_OPTIONS = [
  { value: 'substance', label: 'ใช้สารเสพติด' },
  { value: 'family_conflict', label: 'ปัญหาความสัมพันธ์ในครอบครัว' },
  { value: 'stress', label: 'ความเครียด / ความกดดัน' },
  { value: 'debt_economy', label: 'ปัญหาหนี้สิน / เศรษฐกิจ' },
  { value: 'school_violence', label: 'ความรุนแรงในสถานศึกษา' },
  { value: 'quarrel', label: 'การทะเลาะวิวาท / ความขัดแย้ง' },
  { value: 'unknown', label: 'ไม่สามารถระบุได้' },
  { value: 'other', label: 'อื่น ๆ โปรดระบุ' }
]

const WARNING_SIGN_OPTIONS = [
  { value: 'insomnia', label: 'ไม่หลับไม่นอน' },
  { value: 'pacing', label: 'เดินไปเดินมา' },
  { value: 'talking_alone', label: 'พูดจาคนเดียว' },
  { value: 'irritable', label: 'หงุดหงิดฉุนเฉี่ยว' },
  { value: 'paranoid', label: 'เที่ยวหวาดระแวง' },
  { value: 'none', label: 'ไม่พบ 5 สัญญาณเตือน' }
]

const CANNOT_ASSIST_OPTIONS = [
  { value: 'deceased', label: 'ผู้ก่อเหตุเสียชีวิต' },
  { value: 'legal_process', label: 'เข้าสู่กระบวนการทางกฎหมาย' },
  { value: 'refused', label: 'ปฏิเสธการช่วยเหลือ' },
  { value: 'insufficient_info', label: 'ข้อมูลไม่เพียงพอ' }
]

const FOLLOWUP_OPTIONS = [
  { value: 'medication_monitoring', label: 'ติดตามการรักษา การรับประทานยา และประเมินอาการทางจิตเวชอย่างต่อเนื่อง' },
  { value: 'home_visit', label: 'ประสานหน่วยงานและเครือข่ายในพื้นที่ติดตามเยี่ยมบ้านและประเมินความเสี่ยงต่อการก่อเหตุความรุนแรงซ้ำ' },
  { value: 'detention_care', label: 'ประสานการดูแลรักษาผู้ก่อเหตุระหว่างการควบคุมตัวหรือคุมขัง' },
  { value: 'other', label: 'การช่วยเหลืออื่น ๆ' }
]

const IMPACT_GROUPS = [
  { key: 'dmh_staff', label: 'บุคลากรในสังกัดกรมสุขภาพจิต' },
  { key: 'other_officer', label: 'เจ้าหน้าที่หน่วยงานอื่น' },
  { key: 'public', label: 'ประชาชน' },
  { key: 'perpetrator', label: 'ผู้ก่อเหตุ' }
]
const IMPACT_COLS = ['dead', 'injured', 'hospital_treat', 'observe', 'dc', 'admit', 'refer']

const AFFECTED_ASSIST_OPTIONS = [
  { value: 'mental_assessment', label: 'ประเมินสุขภาพจิตเบื้องต้น' },
  { value: 'pfa', label: 'ให้การช่วยเหลือด้านจิตใจ/ปฐมพยาบาลทางใจ' },
  { value: 'counseling', label: 'ให้คำปรึกษาด้านสุขภาพจิต' },
  { value: 'refer_mental', label: 'ส่งต่อเพื่อรับการรักษาด้านสุขภาพจิต' },
  { value: 'other', label: 'การช่วยเหลืออื่น ๆ' },
  { value: 'cannot_assist', label: 'กรณีช่วยเหลือไม่ได้' }
]

const AGENCY_OPTIONS = [
  { key: 'mcatt', label: 'ทีม MCATT' },
  { key: 'smiv', label: 'ทีม SMI-V' },
  { key: 'ssj', label: 'สำนักงานสาธารณสุขจังหวัด' },
  { key: 'hospital', label: 'โรงพยาบาล/หน่วยบริการสาธารณสุข' },
  { key: 'other', label: 'หน่วยงานอื่น ๆ' }
]

const makeDefaultMatrix = () => ({
  dmh_staff: { dead: 0, injured: 0, hospital_treat: 0, observe: 0, dc: 0, admit: 0, refer: 0, total: 0 },
  other_officer: { dead: 0, injured: 0, hospital_treat: 0, observe: 0, dc: 0, admit: 0, refer: 0, total: 0 },
  public: { dead: 0, injured: 0, hospital_treat: 0, observe: 0, dc: 0, admit: 0, refer: 0, total: 0 },
  perpetrator: { dead: 0, injured: 0, hospital_treat: 0, observe: 0, dc: 0, admit: 0, refer: 0, total: 0 }
})

const makeDefaultAgencies = () => ({
  mcatt: { checked: false, detail: '' },
  smiv: { checked: false, detail: '' },
  ssj: { checked: false, detail: '' },
  hospital: { checked: false, detail: '' },
  other: { checked: false, detail: '' }
})

const getThaiCurrentDateTime = () => {
  const now = new Date()
  const dateFormatter = new Intl.DateTimeFormat('en-CA', { timeZone: 'Asia/Bangkok', year: 'numeric', month: '2-digit', day: '2-digit' })
  const timeFormatter = new Intl.DateTimeFormat('en-GB', { timeZone: 'Asia/Bangkok', hour: '2-digit', minute: '2-digit', hour12: false })
  return { date: dateFormatter.format(now), time: timeFormatter.format(now) }
}
const currentThaiDT = getThaiCurrentDateTime()

const formData = reactive({
  title: '',
  province: 'ขอนแก่น',
  health_region: 'เขตสุขภาพที่ 7',
  perpetrator_age: null,
  perpetrator_gender: '',
  incident_date: currentThaiDT.date,
  incident_time: currentThaiDT.time,
  incident_location: '',
  characteristics: '',
  investigation_report: '',
  // Section 4
  perp_history_type: '',
  psych_hospital_name: '',
  psych_diagnosis_code: '',
  psych_treatment_status: '',
  psych_substance_f10_f19: '',
  psych_substance_types: [],
  psych_substance_other: '',
  psych_insufficient_reason: '',
  psych_history_smiv_v1: false,
  psych_history_smiv_v2: false,
  psych_history_smiv_v3: false,
  psych_history_smiv_v4: false,
  verification_status: 'pending',
  verified_by_name: '',
  verified_by_position: '',
  verified_at: null,
  verification_notes: '',
  // Section 5-8
  trigger_factors: [],
  trigger_factors_other: '',
  warning_signs: [],
  perp_assist_status: '',
  perp_assist_treatment: false,
  perp_assist_hospital: '',
  perp_assist_diagnosis: '',
  perp_assist_smiv_v1: false,
  perp_assist_smiv_v2: false,
  perp_assist_smiv_v3: false,
  perp_assist_smiv_v4: false,
  perp_assist_other: false,
  perp_assist_other_detail: '',
  perp_cannot_assist_reasons: [],
  followup_plans: [],
  followup_plans_other: '',
  // Section 9
  has_impact: false,
  impact_matrix: makeDefaultMatrix(),
  impact_refer_hospital: '',
  // Section 10-11
  affected_assists: [],
  affected_assist_other: '',
  affected_cannot_assist_reason: '',
  coordinating_agencies: makeDefaultAgencies(),
  // Reporter
  reporter_name: '',
  reporter_agency: '',
  reporter_phone: ''
})

const recalcRowTotal = (grpKey) => {
  const row = formData.impact_matrix[grpKey]
  if (row) {
    row.total = (Number(row.dead) || 0) + (Number(row.injured) || 0)
  }
}

const impactColTotal = (col) => {
  return IMPACT_GROUPS.reduce((sum, g) => sum + (Number(formData.impact_matrix[g.key]?.[col]) || 0), 0)
}

const ensurePsychDefaults = () => {
  if (isStep2Authorized.value) {
    if (!formData.verified_by_name) formData.verified_by_name = currentUser.value.name
    if (!formData.verified_by_position) {
      formData.verified_by_position = isChildPsych.value
        ? 'ผู้ตรวจสอบประวัติเด็กและวัยรุ่น (< 18 ปี) ส.เด็กอีสาน'
        : 'พยาบาลวิชาชีพชำนาญการ (ผู้ตรวจสอบประวัติจิตเวช)'
    }
    if (!formData.verification_status || formData.verification_status === 'pending') formData.verification_status = 'verified'
    if (!formData.verification_notes) formData.verification_notes = 'ตรวจสอบและยืนยันประวัติการรักษาทางจิตเวชเรียบร้อยแล้ว'
  }
}

watch(() => props.initialData, (newVal) => {
  if (newVal && Object.keys(newVal).length) {
    Object.assign(formData, newVal)
    // Ensure nested structures always exist
    const defMat = makeDefaultMatrix()
    if (newVal.impact_matrix && typeof newVal.impact_matrix === 'object') {
      for (const k of Object.keys(defMat)) {
        defMat[k] = { ...defMat[k], ...(newVal.impact_matrix[k] || {}) }
      }
    }
    formData.impact_matrix = defMat

    const defAg = makeDefaultAgencies()
    if (newVal.coordinating_agencies && typeof newVal.coordinating_agencies === 'object') {
      for (const k of Object.keys(defAg)) {
        defAg[k] = { ...defAg[k], ...(newVal.coordinating_agencies[k] || {}) }
      }
    }
    formData.coordinating_agencies = defAg

    if (!Array.isArray(formData.psych_substance_types)) formData.psych_substance_types = []
    if (!Array.isArray(formData.trigger_factors)) formData.trigger_factors = []
    if (!Array.isArray(formData.warning_signs)) formData.warning_signs = []
    if (!Array.isArray(formData.perp_cannot_assist_reasons)) formData.perp_cannot_assist_reasons = []
    if (!Array.isArray(formData.followup_plans)) formData.followup_plans = []
    if (!Array.isArray(formData.affected_assists)) formData.affected_assists = []

    if (!formData.investigation_report && formData.characteristics) {
      formData.investigation_report = formData.characteristics
    }
    ensurePsychDefaults()
  }
}, { deep: true, immediate: true })

watch([isPsychHospital, isChildPsych], () => ensurePsychDefaults())

const handleSubmit = () => {
  if (isFormReadOnly.value) {
    alert('กรุณาเข้าสู่ระบบก่อนทำการบันทึกข้อมูล')
    return
  }
  emit('submit', JSON.parse(JSON.stringify(formData)))
}

const handleQuickVerify = async () => {
  if (isFormReadOnly.value || !isStep2Authorized.value || !props.incidentId) return
  isVerifying.value = true
  try {
    const finalStatus = formData.verification_status || 'verified'
    formData.verification_status = finalStatus
    const payload = {
      perp_history_type: formData.perp_history_type || '',
      psych_hospital_name: formData.psych_hospital_name || '',
      psych_diagnosis_code: formData.psych_diagnosis_code || '',
      psych_treatment_status: formData.psych_treatment_status || '',
      psych_substance_f10_f19: formData.psych_substance_f10_f19 || '',
      psych_substance_types: formData.psych_substance_types || [],
      psych_substance_other: formData.psych_substance_other || '',
      psych_insufficient_reason: formData.psych_insufficient_reason || '',
      psych_history_smiv_v1: !!formData.psych_history_smiv_v1,
      psych_history_smiv_v2: !!formData.psych_history_smiv_v2,
      psych_history_smiv_v3: !!formData.psych_history_smiv_v3,
      psych_history_smiv_v4: !!formData.psych_history_smiv_v4,
      verification_status: finalStatus,
      verified_by_name: formData.verified_by_name || currentUser.value.name,
      verified_by_position: formData.verified_by_position || (isChildPsych.value ? 'ผู้ตรวจสอบประวัติเด็กและวัยรุ่น (< 18 ปี) ส.เด็กอีสาน' : 'พยาบาลวิชาชีพชำนาญการ รพ.จิตเวชขอนแก่นราชนครินทร์'),
      verification_notes: formData.verification_notes || 'ตรวจสอบและยืนยันประวัติการรักษาทางจิตเวชเรียบร้อยแล้ว',
      // Sections 5-8
      trigger_factors: formData.trigger_factors || [],
      trigger_factors_other: formData.trigger_factors_other || '',
      warning_signs: formData.warning_signs || [],
      perp_assist_status: formData.perp_assist_status || '',
      perp_assist_treatment: !!formData.perp_assist_treatment,
      perp_assist_hospital: formData.perp_assist_hospital || '',
      perp_assist_diagnosis: formData.perp_assist_diagnosis || '',
      perp_assist_smiv_v1: !!formData.perp_assist_smiv_v1,
      perp_assist_smiv_v2: !!formData.perp_assist_smiv_v2,
      perp_assist_smiv_v3: !!formData.perp_assist_smiv_v3,
      perp_assist_smiv_v4: !!formData.perp_assist_smiv_v4,
      perp_assist_other: !!formData.perp_assist_other,
      perp_assist_other_detail: formData.perp_assist_other_detail || '',
      perp_cannot_assist_reasons: formData.perp_cannot_assist_reasons || [],
      followup_plans: formData.followup_plans || [],
      followup_plans_other: formData.followup_plans_other || ''
    }

    const updated = await $fetch(`/api/incidents/${props.incidentId}/verify-psychiatric`, {
      method: 'PUT',
      body: payload
    })
    Object.assign(formData, updated)
    emit('verified', updated)
    alert(finalStatus === 'verified'
      ? 'รับรองผลการตรวจสอบประวัติจิตเวช (Step 2) สำเร็จเรียบร้อยแล้ว!'
      : 'บันทึกข้อมูลเรียบร้อยแล้ว (สถานะ: รอข้อมูลเพิ่มเติม)'
    )
  } catch (err) {
    alert('เกิดข้อผิดพลาดในการบันทึก: ' + (err.data?.detail || err.message))
  } finally {
    isVerifying.value = false
  }
}
</script>
