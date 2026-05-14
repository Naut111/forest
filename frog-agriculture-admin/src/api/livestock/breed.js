import request from '@/utils/request'

export function listBreed(query) {
  return request({ url: '/livestock/breed/list', method: 'get', params: query })
}

export function getBreed(breedId) {
  return request({ url: '/livestock/breed/' + breedId, method: 'get' })
}

export function addBreed(data) {
  return request({ url: '/livestock/breed', method: 'post', data })
}

export function updateBreed(data) {
  return request({ url: '/livestock/breed', method: 'put', data })
}

export function delBreed(breedIds) {
  return request({ url: '/livestock/breed/' + breedIds, method: 'delete' })
}
