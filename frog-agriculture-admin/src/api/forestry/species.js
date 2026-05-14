import request from '@/utils/request'

export function listTreeSpecies(query) {
  return request({ url: '/forestry/species/list', method: 'get', params: query })
}

export function getTreeSpecies(speciesId) {
  return request({ url: '/forestry/species/' + speciesId, method: 'get' })
}

export function addTreeSpecies(data) {
  return request({ url: '/forestry/species', method: 'post', data })
}

export function updateTreeSpecies(data) {
  return request({ url: '/forestry/species', method: 'put', data })
}

export function delTreeSpecies(speciesIds) {
  return request({ url: '/forestry/species/' + speciesIds, method: 'delete' })
}
