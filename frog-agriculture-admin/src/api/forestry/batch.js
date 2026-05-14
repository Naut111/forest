import request from '@/utils/request'

export function listPlantBatch(query) {
  return request({ url: '/forestry/batch/list', method: 'get', params: query })
}

export function getPlantBatch(batchId) {
  return request({ url: '/forestry/batch/' + batchId, method: 'get' })
}

export function addPlantBatch(data) {
  return request({ url: '/forestry/batch', method: 'post', data })
}

export function updatePlantBatch(data) {
  return request({ url: '/forestry/batch', method: 'put', data })
}

export function delPlantBatch(batchIds) {
  return request({ url: '/forestry/batch/' + batchIds, method: 'delete' })
}
