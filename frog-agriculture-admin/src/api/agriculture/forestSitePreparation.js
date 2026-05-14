import request from '@/utils/request'

export function listForestSitePreparation(query) {
  return request({ url: '/agriculture/forestSitePreparation/list', method: 'get', params: query })
}

export function getForestSitePreparation(preparationId) {
  return request({ url: '/agriculture/forestSitePreparation/' + preparationId, method: 'get' })
}

export function addForestSitePreparation(data) {
  return request({ url: '/agriculture/forestSitePreparation', method: 'post', data: data })
}

export function updateForestSitePreparation(data) {
  return request({ url: '/agriculture/forestSitePreparation', method: 'put', data: data })
}

export function delForestSitePreparation(preparationId) {
  return request({ url: '/agriculture/forestSitePreparation/' + preparationId, method: 'delete' })
}