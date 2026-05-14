import request from '@/utils/request'

export function listForestVolumeEstimation(query) {
  return request({ url: '/agriculture/forestVolumeEstimation/list', method: 'get', params: query })
}

export function getForestVolumeEstimation(estimationId) {
  return request({ url: '/agriculture/forestVolumeEstimation/' + estimationId, method: 'get' })
}

export function addForestVolumeEstimation(data) {
  return request({ url: '/agriculture/forestVolumeEstimation', method: 'post', data: data })
}

export function updateForestVolumeEstimation(data) {
  return request({ url: '/agriculture/forestVolumeEstimation', method: 'put', data: data })
}

export function delForestVolumeEstimation(estimationId) {
  return request({ url: '/agriculture/forestVolumeEstimation/' + estimationId, method: 'delete' })
}