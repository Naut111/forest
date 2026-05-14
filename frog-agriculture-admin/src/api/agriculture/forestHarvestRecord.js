import request from '@/utils/request'

export function listForestHarvestRecord(query) {
  return request({ url: '/agriculture/forestHarvestRecord/list', method: 'get', params: query })
}

export function getForestHarvestRecord(harvestId) {
  return request({ url: '/agriculture/forestHarvestRecord/' + harvestId, method: 'get' })
}

export function addForestHarvestRecord(data) {
  return request({ url: '/agriculture/forestHarvestRecord', method: 'post', data: data })
}

export function updateForestHarvestRecord(data) {
  return request({ url: '/agriculture/forestHarvestRecord', method: 'put', data: data })
}

export function delForestHarvestRecord(harvestId) {
  return request({ url: '/agriculture/forestHarvestRecord/' + harvestId, method: 'delete' })
}