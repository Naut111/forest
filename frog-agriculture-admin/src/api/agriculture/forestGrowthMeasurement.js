import request from '@/utils/request'

export function listForestGrowthMeasurement(query) {
  return request({ url: '/agriculture/forestGrowthMeasurement/list', method: 'get', params: query })
}

export function getForestGrowthMeasurement(measurementId) {
  return request({ url: '/agriculture/forestGrowthMeasurement/' + measurementId, method: 'get' })
}

export function addForestGrowthMeasurement(data) {
  return request({ url: '/agriculture/forestGrowthMeasurement', method: 'post', data: data })
}

export function updateForestGrowthMeasurement(data) {
  return request({ url: '/agriculture/forestGrowthMeasurement', method: 'put', data: data })
}

export function delForestGrowthMeasurement(measurementId) {
  return request({ url: '/agriculture/forestGrowthMeasurement/' + measurementId, method: 'delete' })
}