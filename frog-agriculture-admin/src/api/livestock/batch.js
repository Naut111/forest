import request from '@/utils/request'

export function listBreedBatch(query) {
  return request({ url: '/livestock/batch/list', method: 'get', params: query })
}

export function getBreedBatch(batchId) {
  return request({ url: '/livestock/batch/' + batchId, method: 'get' })
}

export function addBreedBatch(data) {
  return request({ url: '/livestock/batch', method: 'post', data })
}

export function updateBreedBatch(data) {
  return request({ url: '/livestock/batch', method: 'put', data })
}

export function delBreedBatch(batchIds) {
  return request({ url: '/livestock/batch/' + batchIds, method: 'delete' })
}
