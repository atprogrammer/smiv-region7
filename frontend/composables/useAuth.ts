import { ref, computed } from 'vue'

export interface UserRole {
  role: 'mhc' | 'psychiatric_hospital' | 'child_psychiatric' | 'admin' | 'guest'
  username: string
  name: string
  agency: string
  step: number
  description: string
  avatarColor: string
  position?: string
  access_token?: string
}

export const TEST_CREDENTIALS = [
  {
    role: 'mhc',
    step: 1,
    roleTitle: 'สิทธิ์ที่ 1: เจ้าหน้าที่ศูนย์สุขภาพจิตที่ 7',
    username: 'mhc_officer',
    password: 'password123',
    agency: 'ศูนย์สุขภาพจิตที่ 7 ขอนแก่น',
    description: 'นำเข้า Excel (Append), คีย์และแก้ไขได้ครบทุกข้อ 1–11 (ลบได้เฉพาะเคสของตนเอง)',
    badgeColor: 'bg-sky-100 text-sky-800 border-sky-200',
    btnGradient: 'from-sky-600 to-indigo-600'
  },
  {
    role: 'psychiatric_hospital',
    step: 2,
    roleTitle: 'สิทธิ์ที่ 2: เจ้าหน้าที่ รพ.จิตเวชขอนแก่นราชนครินทร์ (Final Approve)',
    username: 'psych_officer',
    password: 'password123',
    agency: 'โรงพยาบาลจิตเวชขอนแก่นราชนครินทร์',
    description: 'ทำได้ครบทุกข้อ 1–11 + สิทธิ์พิเศษกด Approve ตรวจสอบความถูกต้องครั้งสุดท้ายเพื่อปลดล็อกส่งออก Word/PDF',
    badgeColor: 'bg-blue-100 text-blue-800 border-blue-200',
    btnGradient: 'from-blue-600 to-sky-500'
  },
  {
    role: 'child_psychiatric',
    step: 2,
    roleTitle: 'สิทธิ์ที่ 3: เจ้าหน้าที่ ส.เด็กอีสาน',
    username: 'child_psych_officer',
    password: 'password123',
    agency: 'สถาบันสุขภาพจิตเด็กและวัยรุ่นภาคตะวันออกเฉียงเหนือ (ส.เด็กอีสาน)',
    description: 'นำเข้า Excel (Append), คีย์และแก้ไขได้ครบทุกข้อ 1–11 (ลบได้เฉพาะเคสของตนเอง)',
    badgeColor: 'bg-teal-100 text-teal-800 border-teal-200',
    btnGradient: 'from-teal-600 to-emerald-600'
  },
  {
    role: 'admin',
    step: 0,
    roleTitle: 'สิทธิ์ที่ 4: ผู้ดูแลระบบ (Admin 07)',
    username: 'admin07',
    password: 'password123',
    agency: 'ผู้ดูแลระบบกลาง เขตสุขภาพที่ 7 (Admin 07)',
    description: 'จัดการข้อมูลได้ทุกอย่าง (ข้อ 1–11, นำเข้า Excel Append/Replace, ลบได้ทุกเคส) — Final Approve เฉพาะ รพจ.ขอนแก่น',
    badgeColor: 'bg-blue-900 text-sky-200 border-blue-800',
    btnGradient: 'from-blue-900 to-sky-700'
  }
]

export const PRESET_ROLES: Record<string, UserRole> = {
  mhc: {
    role: 'mhc',
    username: 'mhc_officer',
    name: 'เจ้าหน้าที่ศูนย์สุขภาพจิตที่ 7',
    agency: 'ศูนย์สุขภาพจิตที่ 7 ขอนแก่น',
    step: 1,
    description: 'บันทึกข้อมูลเหตุการณ์เบื้องต้น, ผลกระทบ, และส่งต่อ รพ.จิตเวช (Step 1)',
    avatarColor: 'from-sky-500 to-indigo-600',
    position: 'นักวิชาการสาธารณสุขปฏิบัติการ'
  },
  psychiatric_hospital: {
    role: 'psychiatric_hospital',
    username: 'psych_officer',
    name: 'เจ้าหน้าที่ รพ.จิตเวชขอนแก่นราชนครินทร์ (หน.ทีม SAT)',
    agency: 'รพ.จิตเวชขอนแก่นราชนครินทร์',
    step: 2,
    description: 'ตรวจสอบข้อเท็จจริงข้อ 4–8 (อายุ >= 18 ปี) และกด Approve รายงาน (หน.ทีม SAT) ก่อนส่งส่วนกลาง',
    avatarColor: 'from-blue-600 to-sky-500',
    position: 'หน.ทีม SAT / พยาบาลวิชาชีพชำนาญการ'
  },
  child_psychiatric: {
    role: 'child_psychiatric',
    username: 'child_psych_officer',
    name: 'เจ้าหน้าที่ ส.เด็กอีสาน (< 18 ปี)',
    agency: 'สถาบันสุขภาพจิตเด็กและวัยรุ่นภาคตะวันออกเฉียงเหนือ (ส.เด็กอีสาน)',
    step: 2,
    description: 'ตรวจสอบข้อเท็จจริงข้อ 4 (ผู้ก่อเหตุอายุต่ำกว่า 18 ปี) และรับรองผล (Step 2)',
    avatarColor: 'from-teal-600 to-emerald-600',
    position: 'ผู้ตรวจสอบประวัติเด็กและวัยรุ่น (< 18 ปี)'
  },
  admin: {
    role: 'admin',
    username: 'admin07',
    name: 'ผู้ดูแลระบบ (Admin 07)',
    agency: 'ผู้ดูแลระบบกลาง เขตสุขภาพที่ 7 (Admin 07)',
    step: 0,
    description: 'จัดการข้อมูลได้ทุกอย่าง (ข้อ 1–11 ทุกช่วงอายุ, Approve รายงาน, นำเข้า Excel, ลบข้อมูล)',
    avatarColor: 'from-blue-900 to-sky-700',
    position: 'ผู้ดูแลระบบสารสนเทศ เขตสุขภาพที่ 7 (Admin 07)'
  }
}

// Global reactive state across the app
const isLoggedIn = ref(false)
const authToken = ref<string | null>(null)
const currentRoleKey = ref<'mhc' | 'psychiatric_hospital' | 'child_psychiatric' | 'admin' | null>(null)
const currentUserProfile = ref<any>(null)
const isInitialized = ref(false)

export function useAuth() {
  const currentUser = computed<UserRole>(() => {
    if (isLoggedIn.value && currentUserProfile.value) {
      const p = currentUserProfile.value
      return {
        role: p.role,
        username: p.username,
        name: p.display_name || p.role_name_th || PRESET_ROLES[p.role]?.name || 'เจ้าหน้าที่',
        agency: p.agency || PRESET_ROLES[p.role]?.agency || '',
        step: p.step !== undefined ? p.step : (p.role === 'mhc' ? 1 : 2),
        description: PRESET_ROLES[p.role]?.description || '',
        avatarColor: p.role === 'admin' ? 'from-slate-800 to-indigo-900' : (p.role === 'child_psychiatric' ? 'from-teal-600 to-emerald-600' : (p.role === 'psychiatric_hospital' ? 'from-purple-600 to-pink-600' : 'from-sky-500 to-indigo-600')),
        position: p.position || '',
        access_token: authToken.value || undefined
      }
    }
    if (isLoggedIn.value && currentRoleKey.value && PRESET_ROLES[currentRoleKey.value]) {
      return PRESET_ROLES[currentRoleKey.value]
    }
    return {
      role: 'guest',
      username: 'guest',
      name: 'ผู้เยี่ยมชม (ยังไม่ได้เข้าสู่ระบบ)',
      agency: 'เขตสุขภาพที่ 7',
      step: 0,
      description: 'สามารถดูข้อมูลและสถิติได้ (เข้าสู่ระบบเพื่อเพิ่ม ลบ หรือแก้ไขข้อมูล)',
      avatarColor: 'from-slate-400 to-slate-500'
    }
  })

  const currentRole = computed(() => currentRoleKey.value)
  const isMHC = computed(() => isLoggedIn.value && currentRoleKey.value === 'mhc')
  const isPsychHospital = computed(() => isLoggedIn.value && currentRoleKey.value === 'psychiatric_hospital')
  const isChildPsych = computed(() => isLoggedIn.value && currentRoleKey.value === 'child_psychiatric')
  const isAdmin = computed(() => isLoggedIn.value && currentRoleKey.value === 'admin')
  const isStep2Verifier = computed(() => isPsychHospital.value || isChildPsych.value)
  // Exclusive Final Approval authority: ONLY รพ.จิตเวชขอนแก่นราชนครินทร์ (psychiatric_hospital)
  const canApproveSAT = computed(() => isPsychHospital.value)
  const canImportExcel = computed(() => isLoggedIn.value)
  const canCreateIncident = computed(() => isLoggedIn.value)
  const canDeleteIncident = (item: any) => {
    if (!isLoggedIn.value || !item) return false
    if (isAdmin.value) return true
    return !!item.created_by_username && item.created_by_username === currentUser.value.username
  }
  const isGuest = computed(() => !isLoggedIn.value)

  const setAuthSession = (profile: any) => {
    isLoggedIn.value = true
    authToken.value = profile.access_token || null
    currentRoleKey.value = profile.role
    currentUserProfile.value = profile

    if (process.client) {
      if (profile.access_token) {
        localStorage.setItem('svirs_token', profile.access_token)
      }
      localStorage.setItem('svirs_user_role', profile.role)
      localStorage.setItem('svirs_user_profile', JSON.stringify(profile))
    }
  }

  const logout = () => {
    isLoggedIn.value = false
    authToken.value = null
    currentRoleKey.value = null
    currentUserProfile.value = null

    if (process.client) {
      localStorage.removeItem('svirs_token')
      localStorage.removeItem('svirs_user_role')
      localStorage.removeItem('svirs_user_profile')
    }
  }

  const loginWithCredentials = async (username: string, password: string): Promise<boolean> => {
    try {
      const res = await $fetch<any>('/api/auth/login', {
        method: 'POST',
        body: { username, password }
      })
      if (res && res.role) {
        setAuthSession(res)
        return true
      }
      return false
    } catch (err) {
      throw err
    }
  }

  const initAuth = () => {
    if (!process.client || isInitialized.value) return
    isInitialized.value = true

    const savedToken = localStorage.getItem('svirs_token')
    const savedRole = localStorage.getItem('svirs_user_role') as 'mhc' | 'psychiatric_hospital' | 'child_psychiatric' | 'admin' | null
    const savedProfileStr = localStorage.getItem('svirs_user_profile')

    if (savedToken && savedRole && PRESET_ROLES[savedRole]) {
      isLoggedIn.value = true
      authToken.value = savedToken
      currentRoleKey.value = savedRole
      if (savedProfileStr) {
        try {
          currentUserProfile.value = JSON.parse(savedProfileStr)
        } catch (e) {
          currentUserProfile.value = PRESET_ROLES[savedRole]
        }
      } else {
        currentUserProfile.value = PRESET_ROLES[savedRole]
      }
    } else {
      isLoggedIn.value = false
      authToken.value = null
      currentRoleKey.value = null
      currentUserProfile.value = null
    }
  }

  return {
    isLoggedIn,
    isGuest,
    token: authToken,
    currentUser,
    currentRole,
    isMHC,
    isPsychHospital,
    isChildPsych,
    isAdmin,
    isStep2Verifier,
    canApproveSAT,
    canImportExcel,
    canCreateIncident,
    canDeleteIncident,
    rolesList: Object.values(PRESET_ROLES),
    testCredentials: TEST_CREDENTIALS,
    setAuthSession,
    loginWithCredentials,
    logout,
    initAuth
  }
}
