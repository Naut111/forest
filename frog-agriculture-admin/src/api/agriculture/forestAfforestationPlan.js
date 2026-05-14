import request from '@/utils/request'

export function listForestAfforestationPlan(query) {
  return request({ url: '/agriculture/forestAfforestationPlan/list', method: 'get', params: query })
}

export function getForestAfforestationPlan(planId) {
  return request({ url: '/agriculture/forestAfforestationPlan/' + planId, method: 'get' })
}

export function addForestAfforestationPlan(data) {
  return request({ url: '/agriculture/forestAfforestationPlan', method: 'post', data: data })
}

export function updateForestAfforestationPlan(data) {
  return request({ url: '/agriculture/forestAfforestationPlan', method: 'put', data: data })
}

export function delForestAfforestationPlan(planId) {
  return request({ url: '/agriculture/forestAfforestationPlan/' + planId, method: 'delete' })
}