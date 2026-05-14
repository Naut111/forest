import request from '@/utils/request'

export function listForestLand(query) {
  return request({ url: '/forestry/land/list', method: 'get', params: query })
}

export function getForestLand(landId) {
  return request({ url: '/forestry/land/' + landId, method: 'get' })
}

export function addForestLand(data) {
  return request({ url: '/forestry/land', method: 'post', data })
}

export function updateForestLand(data) {
  return request({ url: '/forestry/land', method: 'put', data })
}

export function delForestLand(landIds) {
  return request({ url: '/forestry/land/' + landIds, method: 'delete' })
}
