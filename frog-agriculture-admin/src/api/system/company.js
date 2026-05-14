import request from '@/utils/request'

// 查询企业列表
export function listCompany(query) {
  return request({ url: '/system/company/list', method: 'get', params: query })
}

// 查询企业详细
export function getCompany(companyId) {
  return request({ url: '/system/company/' + companyId, method: 'get' })
}

// 新增企业
export function addCompany(data) {
  return request({ url: '/system/company', method: 'post', data })
}

// 修改企业
export function updateCompany(data) {
  return request({ url: '/system/company', method: 'put', data })
}

// 删除企业
export function delCompany(companyIds) {
  return request({ url: '/system/company/' + companyIds, method: 'delete' })
}

// 查询所有企业（不分页）
export function listAllCompany() {
  return request({ url: '/system/company/all', method: 'get' })
}
