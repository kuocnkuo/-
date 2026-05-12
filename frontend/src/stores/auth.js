import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import client from '@/api/client'

export const useAuthStore = defineStore('auth', () => {
  const token = ref(localStorage.getItem('token') || '')
  const role = ref(localStorage.getItem('role') || '')
  const userName = ref(localStorage.getItem('userName') || '')
  const residentId = ref(Number(localStorage.getItem('residentId')) || null)

  const isLoggedIn = computed(() => !!token.value)
  const isPortalUser = computed(() => ['family', 'resident'].includes(role.value))

  async function adminLogin(phone, password) {
    const res = await client.post('/auth/login', { phone, password })
    _save(res)
  }

  async function portalLogin(familyPhone, residentIdVal) {
    const res = await client.post('/auth/portal-login', {
      family_phone: familyPhone,
      resident_id: residentIdVal,
    })
    _save(res, residentIdVal)
  }

  function _save(res, rid = null) {
    token.value = res.access_token
    role.value = res.role
    userName.value = res.user_name
    localStorage.setItem('token', res.access_token)
    localStorage.setItem('role', res.role)
    localStorage.setItem('userName', res.user_name)
    if (rid) {
      residentId.value = rid
      localStorage.setItem('residentId', rid)
    }
  }

  function logout() {
    token.value = ''
    role.value = ''
    userName.value = ''
    residentId.value = null
    localStorage.clear()
  }

  return { token, role, userName, residentId, isLoggedIn, isPortalUser, adminLogin, portalLogin, logout }
})
