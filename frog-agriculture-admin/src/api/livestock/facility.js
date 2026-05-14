import request from '@/utils/request'

export function listFacility(query) {
  return request({ url: '/livestock/facility/list', method: 'get', params: query })
}

export function getFacility(facilityId) {
  return request({ url: '/livestock/facility/' + facilityId, method: 'get' })
}

export function addFacility(data) {
  return request({ url: '/livestock/facility', method: 'post', data })
}

export function updateFacility(data) {
  return request({ url: '/livestock/facility', method: 'put', data })
}

export function delFacility(facilityIds) {
  return request({ url: '/livestock/facility/' + facilityIds, method: 'delete' })
}
