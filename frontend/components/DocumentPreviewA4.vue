<template>
  <div class="flex flex-col items-center">
    <!-- Action Toolbar (Hidden when printing) -->
    <div class="no-print w-full max-w-[210mm] mb-4 flex flex-wrap items-center justify-between gap-3 bg-white p-3 rounded-xl border border-slate-200 shadow-sm">
      <div class="flex items-center gap-2">
        <span class="text-xs font-semibold px-2.5 py-1 rounded bg-slate-100 text-slate-700">โหมดแสดงตัวอย่าง A4 เสมือนจริง (11 ข้อ ตรงตามแบบฟอร์มใหม่)</span>
      </div>
      <div class="flex items-center gap-2">
        <button @click="printDocument" type="button" class="px-3 py-1.5 rounded-lg border border-slate-300 hover:bg-slate-50 text-xs font-medium text-slate-700 flex items-center gap-1.5">
          <Printer class="w-3.5 h-3.5" />
          <span>พิมพ์ (Print)</span>
        </button>
        <a
          v-if="incidentId"
          :href="apiUrl(`/api/incidents/${incidentId}/export/docx`)"
          class="px-3 py-1.5 rounded-lg bg-blue-50 border border-blue-200 hover:bg-blue-100 text-xs font-medium text-blue-700 flex items-center gap-1.5"
        >
          <FileText class="w-3.5 h-3.5 text-blue-600" />
          <span>ดาวน์โหลด Word (.docx)</span>
        </a>
        <a
          v-if="incidentId"
          :href="apiUrl(`/api/incidents/${incidentId}/export/pdf`)"
          class="px-3 py-1.5 rounded-lg bg-red-50 border border-red-200 hover:bg-red-100 text-xs font-medium text-red-700 flex items-center gap-1.5"
        >
          <FileDown class="w-3.5 h-3.5 text-red-600" />
          <span>ดาวน์โหลด PDF</span>
        </a>
      </div>
    </div>

    <!-- A4 Document Container -->
    <div class="a4-page border border-slate-300 text-black leading-snug">
      <!-- Top Official Header -->
      <div class="text-center font-bold text-[18px] mb-1">
        แบบฟอร์มรายงานเหตุการณ์ความรุนแรงในสังคม และผลกระทบ
      </div>
      <div class="text-center font-bold text-[17px] mb-0.5">
        สถานการณ์ {{ form.title || '……………………………………………………………………………………………' }}
      </div>
      <div class="text-center text-[16px] mb-3">
        <span class="font-bold">ที่จังหวัด</span> {{ form.province || '.....................................' }}
        <span class="font-bold ml-6">เขตสุขภาพ</span> {{ form.health_region || 'เขตสุขภาพที่ 7' }}
      </div>

      <!-- Main 11-Row Form Table matching template.docx 100% -->
      <table class="w-full border-collapse border border-black text-[14px]">
        <tbody>
          <!-- Row 1 -->
          <tr>
            <td class="w-[22%] border border-black p-1.5 font-bold align-top">1.วันเวลาที่เกิดเหตุ</td>
            <td class="w-[78%] border border-black p-1.5 align-top">{{ formattedThaiDate }}</td>
          </tr>

          <!-- Row 2 -->
          <tr>
            <td class="border border-black p-1.5 font-bold align-top">2.สถานที่เกิดเหตุ</td>
            <td class="border border-black p-1.5 align-top min-h-[32px] whitespace-pre-wrap">{{ form.incident_location || '' }}</td>
          </tr>

          <!-- Row 3 -->
          <tr>
            <td class="border border-black p-1.5 font-bold align-top">3.รายงานข้อเท็จจริง</td>
            <td class="border border-black p-1.5 align-top min-h-[48px] whitespace-pre-wrap">{{ form.investigation_report || form.characteristics || '' }}</td>
          </tr>

          <!-- Row 4: 4. ตรวจสอบข้อเท็จจริง -->
          <tr>
            <td class="border border-black p-1.5 font-bold align-top">4.ตรวจสอบข้อเท็จจริง</td>
            <td class="border border-black p-1.5 align-top">
              <div class="text-[13px] mb-1.5">
                <strong>คำชี้แจง:</strong> โปรดทำเครื่องหมาย ✓ ที่ตรงกับข้อมูลที่ตรวจสอบพบ (เลือกได้เพียง 1 ข้อ) พร้อมทั้งระบุรายละเอียดที่เกี่ยวข้องให้ครบถ้วน
              </div>

              <table class="w-full border-collapse border border-black text-[13px]">
                <thead>
                  <tr class="bg-[#DAE9F7]">
                    <th colspan="2" class="border border-black p-1 text-center font-bold w-[36%]">รายละเอียดผู้ก่อเหตุ</th>
                    <th class="border border-black p-1 text-center font-bold w-[64%]">ข้อมูลการวินิจฉัยและการประเมินความเสี่ยง (SMI-V)</th>
                  </tr>
                </thead>
                <tbody>
                  <tr class="bg-[#DAE9F7]">
                    <td colspan="3" class="border border-black px-1.5 py-0.5 font-bold">เคยมีประวัติการรักษาหรือการใช้สารเสพติดมาก่อน</td>
                  </tr>
                  <!-- Option 1: psych_only -->
                  <tr>
                    <td class="border border-black p-1 text-center align-top w-7">{{ cb(form.perp_history_type === 'psych_only') }}</td>
                    <td class="border border-black p-1 align-top">
                      เคยมีประวัติได้รับการวินิจฉัยโรคจิตเวช<br />
                      (ได้รับ F00–F99 ยกเว้น F10–F19)
                    </td>
                    <td class="border border-black p-1 align-top leading-tight space-y-0.5">
                      <div>สถานพยาบาล/หน่วยงาน {{ form.perp_history_type === 'psych_only' && form.psych_hospital_name ? form.psych_hospital_name : '....................................................' }}</div>
                      <div>รหัสวินิจฉัยโรค {{ form.perp_history_type === 'psych_only' && form.psych_diagnosis_code ? form.psych_diagnosis_code : '..........................................................' }}</div>
                      <div>
                        สถานะการรักษา
                        {{ cb(form.perp_history_type === 'psych_only' && form.psych_treatment_status === 'continuous') }} รักษาต่อเนื่อง &nbsp;
                        {{ cb(form.perp_history_type === 'psych_only' && form.psych_treatment_status === 'discontinued') }} ขาดยา/ไม่มาตามนัด
                      </div>
                      <div>
                        ผลการประเมิน (SMI-V)
                        {{ cb(form.perp_history_type === 'psych_only' && form.psych_history_smiv_v1) }} V1 &nbsp;
                        {{ cb(form.perp_history_type === 'psych_only' && form.psych_history_smiv_v2) }} V2 &nbsp;
                        {{ cb(form.perp_history_type === 'psych_only' && form.psych_history_smiv_v3) }} V3 &nbsp;
                        {{ cb(form.perp_history_type === 'psych_only' && form.psych_history_smiv_v4) }} V4
                      </div>
                    </td>
                  </tr>
                  <!-- Option 2: psych_and_substance -->
                  <tr>
                    <td class="border border-black p-1 text-center align-top">{{ cb(form.perp_history_type === 'psych_and_substance') }}</td>
                    <td class="border border-black p-1 align-top">
                      เคยมีประวัติได้รับการวินิจฉัยโรคจิตเวช<br />
                      และมีประวัติใช้สารเสพติดร่วมด้วย
                    </td>
                    <td class="border border-black p-1 align-top leading-tight space-y-0.5">
                      <div class="font-bold">การวินิจฉัยความผิดปกติจากการใช้สารเสพติด</div>
                      <div>{{ cb(form.perp_history_type === 'psych_and_substance' && form.psych_substance_f10_f19 === 'has_f10_f19') }} ได้รับรหัสวินิจฉัย F10–F19</div>
                      <div>{{ cb(form.perp_history_type === 'psych_and_substance' && form.psych_substance_f10_f19 === 'no_f10_f19') }} ไม่ได้รับรหัสวินิจฉัย F10–F19</div>
                      <div>สถานพยาบาล/หน่วยงาน {{ form.perp_history_type === 'psych_and_substance' && form.psych_hospital_name ? form.psych_hospital_name : '....................................................' }}</div>
                      <div>รหัสวินิจฉัยโรค {{ form.perp_history_type === 'psych_and_substance' && form.psych_diagnosis_code ? form.psych_diagnosis_code : '..........................................................' }}</div>
                      <div>
                        สถานะการรักษา
                        {{ cb(form.perp_history_type === 'psych_and_substance' && form.psych_treatment_status === 'continuous') }} รักษาต่อเนื่อง &nbsp;
                        {{ cb(form.perp_history_type === 'psych_and_substance' && form.psych_treatment_status === 'discontinued') }} ขาดยา/ไม่มาตามนัด
                      </div>
                      <div class="font-bold">ประเภทสารเสพติด (เลือกได้มากกว่า 1 ข้อ)</div>
                      <div>
                        {{ cb(form.perp_history_type === 'psych_and_substance' && hasIn(form.psych_substance_types, 'yaba_ice')) }} ยาบ้า/ไอซ์ &nbsp;
                        {{ cb(form.perp_history_type === 'psych_and_substance' && hasIn(form.psych_substance_types, 'cannabis')) }} กัญชา &nbsp;
                        {{ cb(form.perp_history_type === 'psych_and_substance' && hasIn(form.psych_substance_types, 'kratom')) }} กระท่อม &nbsp;
                        {{ cb(form.perp_history_type === 'psych_and_substance' && hasIn(form.psych_substance_types, 'other')) }} อื่น ๆ ระบุ {{ form.perp_history_type === 'psych_and_substance' && form.psych_substance_other ? form.psych_substance_other : '................' }}
                      </div>
                      <div>
                        ผลการประเมิน (SMI-V)
                        {{ cb(form.perp_history_type === 'psych_and_substance' && form.psych_history_smiv_v1) }} V1 &nbsp;
                        {{ cb(form.perp_history_type === 'psych_and_substance' && form.psych_history_smiv_v2) }} V2 &nbsp;
                        {{ cb(form.perp_history_type === 'psych_and_substance' && form.psych_history_smiv_v3) }} V3 &nbsp;
                        {{ cb(form.perp_history_type === 'psych_and_substance' && form.psych_history_smiv_v4) }} V4
                      </div>
                    </td>
                  </tr>
                  <!-- Option 3: substance_only -->
                  <tr>
                    <td class="border border-black p-1 text-center align-top">{{ cb(form.perp_history_type === 'substance_only') }}</td>
                    <td class="border border-black p-1 align-top">เคยมีประวัติการใช้ยา/สารเสพติด</td>
                    <td class="border border-black p-1 align-top">
                      สถานพยาบาล/หน่วยงาน {{ form.perp_history_type === 'substance_only' && form.psych_hospital_name ? form.psych_hospital_name : '....................................................' }}
                    </td>
                  </tr>
                  <!-- Group B -->
                  <tr class="bg-[#DAE9F7]">
                    <td colspan="3" class="border border-black px-1.5 py-0.5 font-bold">ไม่เคยมีประวัติการรักษาหรือการใช้สารเสพติดมาก่อน หรือไม่พบประวัติจากการตรวจสอบ</td>
                  </tr>
                  <tr>
                    <td colspan="3" class="border border-black p-1.5 space-y-0.5">
                      <div>
                        {{ cb(form.perp_history_type === 'new_substance_user') }} ผู้ใช้ยา/สารเสพติดรายใหม่ &nbsp;&nbsp;&nbsp;&nbsp;
                        {{ cb(form.perp_history_type === 'no_history') }} ไม่พบประวัติการเจ็บป่วยทางจิตเวชและการใช้สารเสพติด
                      </div>
                      <div>
                        {{ cb(form.perp_history_type === 'insufficient_info') }} ข้อมูลไม่เพียงพอต่อการตรวจสอบ เนื่องจาก {{ form.perp_history_type === 'insufficient_info' && form.psych_insufficient_reason ? form.psych_insufficient_reason : '.............................................................................' }}
                      </div>
                    </td>
                  </tr>
                </tbody>
              </table>
            </td>
          </tr>

          <!-- Row 5: 5. ปัจจัยเกี่ยวข้อง -->
          <tr>
            <td class="border border-black p-1.5 font-bold align-top">5. ปัจจัยเกี่ยวข้อง<br />ที่กระตุ้นต่อการ<br />ก่อเหตุความรุนแรง</td>
            <td class="border border-black p-1.5 align-top space-y-0.5">
              <div class="font-bold">ปัจจัยเกี่ยวข้องที่กระตุ้นต่อการก่อเหตุความรุนแรง (สามารถเลือกได้มากกว่า 1 ข้อ)</div>
              <div>
                {{ cb(hasIn(form.trigger_factors, 'substance')) }} ใช้สารเสพติด &nbsp;&nbsp;&nbsp;&nbsp;
                {{ cb(hasIn(form.trigger_factors, 'family_conflict')) }} ปัญหาความสัมพันธ์ในครอบครัว &nbsp;&nbsp;&nbsp;&nbsp;
                {{ cb(hasIn(form.trigger_factors, 'stress')) }} ความเครียด / ความกดดัน
              </div>
              <div>
                {{ cb(hasIn(form.trigger_factors, 'debt_economy')) }} ปัญหาหนี้สิน / เศรษฐกิจ &nbsp;&nbsp;
                {{ cb(hasIn(form.trigger_factors, 'school_violence')) }} ความรุนแรงในสถานศึกษา &nbsp;&nbsp;
                {{ cb(hasIn(form.trigger_factors, 'quarrel')) }} การทะเลาะวิวาท / ความขัดแย้ง
              </div>
              <div>
                {{ cb(hasIn(form.trigger_factors, 'unknown')) }} ไม่สามารถระบุได้ &nbsp;&nbsp;&nbsp;&nbsp;
                {{ cb(hasIn(form.trigger_factors, 'other')) }} อื่น ๆ โปรดระบุ {{ hasIn(form.trigger_factors, 'other') && form.trigger_factors_other ? form.trigger_factors_other : '...........................................................' }}
              </div>
            </td>
          </tr>

          <!-- Row 6: 6. 5 สัญญาณเตือน -->
          <tr>
            <td class="border border-black p-1.5 font-bold align-top">6. 5 สัญญาณเตือน</td>
            <td class="border border-black p-1.5 align-top space-y-0.5">
              <div class="font-bold">5 สัญญาณเตือน (สามารถเลือกได้มากกว่า 1 ข้อ)</div>
              <div>
                {{ cb(hasIn(form.warning_signs, 'insomnia')) }} ไม่หลับไม่นอน &nbsp;&nbsp;&nbsp;
                {{ cb(hasIn(form.warning_signs, 'pacing')) }} เดินไปเดินมา &nbsp;&nbsp;&nbsp;
                {{ cb(hasIn(form.warning_signs, 'talking_alone')) }} พูดจาคนเดียว &nbsp;&nbsp;&nbsp;
                {{ cb(hasIn(form.warning_signs, 'irritable')) }} หงุดหงิดฉุนเฉี่ยว
              </div>
              <div>
                {{ cb(hasIn(form.warning_signs, 'paranoid')) }} เที่ยวหวาดระแวง &nbsp;&nbsp;&nbsp;
                {{ cb(hasIn(form.warning_signs, 'none')) }} ไม่พบ 5 สัญญาณเตือน
              </div>
            </td>
          </tr>

          <!-- Row 7: 7. การช่วยเหลือที่ดำเนินการแล้ว (ผู้ก่อเหตุ) -->
          <tr>
            <td class="border border-black p-1.5 font-bold align-top">7. การช่วยเหลือ<br />ที่ดำเนินการแล้ว</td>
            <td class="border border-black p-1.5 align-top space-y-0.5">
              <div class="font-bold">การช่วยเหลือและผลการประเมินทางจิตเวชของผู้ก่อเหตุจากเหตุการณ์ครั้งนี้</div>
              <div class="pl-2 font-semibold">{{ cb(form.perp_assist_status === 'can_assist') }} กรณีสามารถให้การช่วยเหลือได้</div>
              <div class="pl-6">
                {{ cb(form.perp_assist_status === 'can_assist' && form.perp_assist_treatment) }} เข้าสู่กระบวนการบำบัดรักษา โปรดระบุสถานพยาบาล/หน่วยงาน {{ form.perp_assist_status === 'can_assist' && form.perp_assist_treatment && form.perp_assist_hospital ? form.perp_assist_hospital : '.............................................' }}
              </div>
              <div class="pl-10">
                รหัสวินิจฉัยโรคจากการรักษาครั้งนี้ {{ form.perp_assist_status === 'can_assist' && form.perp_assist_treatment && form.perp_assist_diagnosis ? form.perp_assist_diagnosis : '........................' }}
                ผลการประเมิน (SMI-V)
                {{ cb(form.perp_assist_status === 'can_assist' && form.perp_assist_treatment && form.perp_assist_smiv_v1) }} V1 &nbsp;
                {{ cb(form.perp_assist_status === 'can_assist' && form.perp_assist_treatment && form.perp_assist_smiv_v2) }} V2 &nbsp;
                {{ cb(form.perp_assist_status === 'can_assist' && form.perp_assist_treatment && form.perp_assist_smiv_v3) }} V3 &nbsp;
                {{ cb(form.perp_assist_status === 'can_assist' && form.perp_assist_treatment && form.perp_assist_smiv_v4) }} V4
              </div>
              <div class="pl-6">
                {{ cb(form.perp_assist_status === 'can_assist' && form.perp_assist_other) }} การช่วยเหลืออื่น ๆ ระบุ {{ form.perp_assist_status === 'can_assist' && form.perp_assist_other && form.perp_assist_other_detail ? form.perp_assist_other_detail : '.........................................................................' }}
              </div>
              <div class="pl-2 font-semibold">{{ cb(form.perp_assist_status === 'cannot_assist') }} กรณีไม่สามารถให้การช่วยเหลือได้</div>
              <div class="pl-6">
                {{ cb(form.perp_assist_status === 'cannot_assist' && hasIn(form.perp_cannot_assist_reasons, 'deceased')) }} ผู้ก่อเหตุเสียชีวิต &nbsp;&nbsp;
                {{ cb(form.perp_assist_status === 'cannot_assist' && hasIn(form.perp_cannot_assist_reasons, 'legal_process')) }} เข้าสู่กระบวนการทางกฎหมาย &nbsp;&nbsp;
                {{ cb(form.perp_assist_status === 'cannot_assist' && hasIn(form.perp_cannot_assist_reasons, 'refused')) }} ปฏิเสธการช่วยเหลือ &nbsp;&nbsp;
                {{ cb(form.perp_assist_status === 'cannot_assist' && hasIn(form.perp_cannot_assist_reasons, 'insufficient_info')) }} ข้อมูลไม่เพียงพอ
              </div>
            </td>
          </tr>

          <!-- Row 8: 8. แผนการติดตามดูแลและดำเนินงานต่อเนื่อง -->
          <tr>
            <td class="border border-black p-1.5 font-bold align-top">8.แผนการติดตามดูแล<br />และดำเนินงานต่อเนื่อง</td>
            <td class="border border-black p-1.5 align-top space-y-0.5">
              <div class="font-bold">แผนการติดตามดูแลผู้ก่อเหตุ (เลือกได้มากกว่า 1 ข้อ)</div>
              <div>{{ cb(hasIn(form.followup_plans, 'medication_monitoring')) }} ติดตามการรักษา การรับประทานยา และประเมินอาการทางจิตเวชอย่างต่อเนื่อง</div>
              <div>{{ cb(hasIn(form.followup_plans, 'home_visit')) }} ประสานหน่วยงานและเครือข่ายในพื้นที่ติดตามเยี่ยมบ้านและประเมินความเสี่ยงต่อการก่อเหตุความรุนแรงซ้ำ</div>
              <div>{{ cb(hasIn(form.followup_plans, 'detention_care')) }} ประสานการดูแลรักษาผู้ก่อเหตุระหว่างการควบคุมตัวหรือคุมขัง</div>
              <div>{{ cb(hasIn(form.followup_plans, 'other')) }} การช่วยเหลืออื่น ๆ {{ hasIn(form.followup_plans, 'other') && form.followup_plans_other ? form.followup_plans_other : '................................................' }}</div>
            </td>
          </tr>

          <!-- Row 9: 9. ผลกระทบจากสถานการณ์ -->
          <tr>
            <td class="border border-black p-1.5 font-bold align-top">9.ผลกระทบจาก<br />สถานการณ์</td>
            <td class="border border-black p-1.5 align-top space-y-1.5">
              <div class="font-bold">
                ผลกระทบจากสถานการณ์ &nbsp;&nbsp; {{ cb(!form.has_impact) }} ไม่มี &nbsp;&nbsp; {{ cb(!!form.has_impact) }} มี (โปรดระบุจำนวนผู้ได้รับผลกระทบ)
              </div>
              <table class="w-full border-collapse border border-black text-[12px] text-center">
                <thead>
                  <tr class="bg-slate-100 font-bold">
                    <th class="border border-black p-1 text-left">ผลกระทบ</th>
                    <th class="border border-black p-1">เสียชีวิต</th>
                    <th class="border border-black p-1">บาดเจ็บ</th>
                    <th class="border border-black p-1">รักษารพ.</th>
                    <th class="border border-black p-1">Observe</th>
                    <th class="border border-black p-1">D/C</th>
                    <th class="border border-black p-1">Admit</th>
                    <th class="border border-black p-1">Refer</th>
                    <th class="border border-black p-1">รวม</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="grp in IMPACT_GROUPS" :key="grp.key">
                    <td class="border border-black p-1 text-left">{{ grp.label }}</td>
                    <td v-for="col in IMPACT_ALL_COLS" :key="col" class="border border-black p-1">
                      {{ form.has_impact && Number(form.impact_matrix?.[grp.key]?.[col]) > 0 ? form.impact_matrix[grp.key][col] : '-' }}
                    </td>
                  </tr>
                  <tr class="font-bold bg-slate-50">
                    <td class="border border-black p-1 text-left">รวมทั้งหมด</td>
                    <td v-for="col in IMPACT_ALL_COLS" :key="col" class="border border-black p-1">
                      {{ colTotal(col) > 0 ? colTotal(col) : '-' }}
                    </td>
                  </tr>
                  <tr>
                    <td colspan="9" class="border border-black p-1 text-left">
                      กรณีมีการส่งต่อ (Refer): โปรดระบุชื่อสถานพยาบาลที่รับการส่งต่อ {{ form.impact_refer_hospital || '.........................................................' }}
                    </td>
                  </tr>
                </tbody>
              </table>
            </td>
          </tr>

          <!-- Row 10: 10. การช่วยเหลือผู้ได้รับผลกระทบ -->
          <tr>
            <td class="border border-black p-1.5 font-bold align-top">10. การช่วยเหลือ<br />ที่ดำเนินการแล้ว</td>
            <td class="border border-black p-1.5 align-top space-y-0.5">
              <div class="font-bold">10. การช่วยเหลือผู้ได้รับผลกระทบ (เลือกได้มากกว่า 1 ข้อ)</div>
              <div class="grid grid-cols-2 gap-x-2">
                <div>{{ cb(hasIn(form.affected_assists, 'mental_assessment')) }} ประเมินสุขภาพจิตเบื้องต้น</div>
                <div>{{ cb(hasIn(form.affected_assists, 'pfa')) }} ให้การช่วยเหลือด้านจิตใจ/ปฐมพยาบาลทางใจ</div>
                <div>{{ cb(hasIn(form.affected_assists, 'counseling')) }} ให้คำปรึกษาด้านสุขภาพจิต</div>
                <div>{{ cb(hasIn(form.affected_assists, 'refer_mental')) }} ส่งต่อเพื่อรับการรักษาด้านสุขภาพจิต</div>
              </div>
              <div>
                {{ cb(hasIn(form.affected_assists, 'other')) }} การช่วยเหลืออื่น ๆ {{ hasIn(form.affected_assists, 'other') && form.affected_assist_other ? form.affected_assist_other : '..........................' }} &nbsp;
                {{ cb(hasIn(form.affected_assists, 'cannot_assist')) }} กรณีช่วยเหลือไม่ได้เนื่องจาก {{ hasIn(form.affected_assists, 'cannot_assist') && form.affected_cannot_assist_reason ? form.affected_cannot_assist_reason : '......................................' }}
              </div>
            </td>
          </tr>

          <!-- Row 11: 11. หน่วยงานที่ร่วมดำเนินการและประสานงาน -->
          <tr>
            <td class="border border-black p-1.5 font-bold align-top">11. หน่วยงานที่ร่วม<br />ดำเนินการและ<br />ประสานงาน</td>
            <td class="border border-black p-1.5 align-top space-y-0.5">
              <div class="font-bold">หน่วยงานที่ร่วมดำเนินการและประสานงาน</div>
              <div>
                {{ agencyText('mcatt', 'ทีม MCATT', 14) }} &nbsp;
                {{ agencyText('smiv', 'ทีม SMI-V', 12) }} &nbsp;
                {{ agencyText('ssj', 'สำนักงานสาธารณสุขจังหวัด', 10) }}
              </div>
              <div>
                {{ agencyText('hospital', 'โรงพยาบาล/หน่วยบริการสาธารณสุข', 16) }} &nbsp;&nbsp;
                {{ agencyText('other', 'หน่วยงานอื่น ๆ', 16) }}
              </div>
            </td>
          </tr>
        </tbody>
      </table>

      <!-- Reporter Signature Block (Matching floating textbox in template.docx) -->
      <div class="mt-5 flex justify-end text-[15px]">
        <div class="w-[320px] space-y-0.5">
          <div>ผู้รายงาน {{ form.reporter_name || '…………………………………………………………' }}</div>
          <div>หน่วยงาน {{ form.reporter_agency || '…………………………………………………………' }}</div>
          <div>โทรศัพท์ {{ form.reporter_phone || '…………………………………………………………' }}</div>
        </div>
      </div>

      <!-- Official Footer -->
      <div class="mt-6 pt-2 border-t border-slate-300 text-center text-[12px] text-slate-700">
        <div>กรุณาส่งแบบรายงานไปที่ กลุ่มภารกิจสุขภาพจิตชุมชนและสังคม กองบริหารระบบบริการสุขภาพจิต</div>
        <div>E-Mail: mcatt.mhso@dmh.mail.go.th &nbsp;&nbsp; เบอร์ติดต่อ 0 2590 8091</div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { Printer, FileText, FileDown } from 'lucide-vue-next'
import { useApi } from '~/composables/useApi'

const { apiUrl } = useApi()
const props = defineProps({
  form: { type: Object, required: true },
  incidentId: { type: [Number, String], default: null }
})

const THAI_MONTHS = [
  '', 'มกราคม', 'กุมภาพันธ์', 'มีนาคม', 'เมษายน', 'พฤษภาคม', 'มิถุนายน',
  'กรกฎาคม', 'สิงหาคม', 'กันยายน', 'ตุลาคม', 'พฤศจิกายน', 'ธันวาคม'
]

const IMPACT_GROUPS = [
  { key: 'dmh_staff', label: 'บุคลากรในสังกัดกรมสุขภาพจิต' },
  { key: 'other_officer', label: 'เจ้าหน้าที่หน่วยงานอื่น' },
  { key: 'public', label: 'ประชาชน' },
  { key: 'perpetrator', label: 'ผู้ก่อเหตุ' }
]
const IMPACT_ALL_COLS = ['dead', 'injured', 'hospital_treat', 'observe', 'dc', 'admit', 'refer', 'total']

const cb = (val) => (val ? '☑' : '☐')
const hasIn = (arr, key) => Array.isArray(arr) && arr.includes(key)

const formattedThaiDate = computed(() => {
  if (!props.form?.incident_date) return 'วันที่...........เดือน...........พ.ศ. .......... เวลา............น.'
  const parts = String(props.form.incident_date).split('-')
  if (parts.length !== 3) return props.form.incident_date
  const y = parseInt(parts[0]) + 543
  const m = THAI_MONTHS[parseInt(parts[1])] || ''
  const d = parseInt(parts[2])
  const t = props.form.incident_time ? `${props.form.incident_time} น.` : '............น.'
  return `วันที่ ${d} เดือน ${m} พ.ศ. ${y} เวลา ${t}`
})

const colTotal = (col) => {
  if (!props.form?.has_impact) return 0
  return IMPACT_GROUPS.reduce((sum, g) => sum + (Number(props.form.impact_matrix?.[g.key]?.[col]) || 0), 0)
}

const agencyText = (key, label, dots = 12) => {
  const item = props.form?.coordinating_agencies?.[key] || {}
  const chk = !!item.checked
  const det = (item.detail || '').trim()
  return `${cb(chk)} ${label} ระบุ${chk && det ? ' ' + det : '.'.repeat(dots)}`
}

const printDocument = () => {
  if (process.client) window.print()
}
</script>
