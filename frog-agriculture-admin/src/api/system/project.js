import request from '@/utils/request'

// 查询项目列表
export function listProject(query) {
  return request({ url: '/system/project/list', method: 'get', params: query })
}

// 查询项目详细
export function getProject(projectId) {
  return request({ url: '/system/project/' + projectId, method: 'get' })
}

// 新增项目
export function addProject(data) {
  return request({ url: '/system/project', method: 'post', data })
}

// 修改项目
export function updateProject(data) {
  return request({ url: '/system/project', method: 'put', data })
}

// 删除项目
export function delProject(projectIds) {
  return request({ url: '/system/project/' + projectIds, method: 'delete' })
}

// 查询所有项目（不分页）
export function listAllProject() {
  return request({ url: '/system/project/all', method: 'get' })
}

// 按企业查询项目（不分页）
export function listAllByCompany(companyId) {
  return request({ url: '/system/project/all', method: 'get', params: { companyId } })
}
