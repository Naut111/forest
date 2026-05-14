import request from '@/utils/request'

// 查询资产数据列表
export function listAssetData(query) {
  return request({
    url: '/agriculture/assetData/list',
    method: 'get',
    params: query
  })
}

// 获取资产数据详细信息
export function getAssetData(assetId) {
  return request({
    url: '/agriculture/assetData/' + assetId,
    method: 'get'
  })
}

// 新增资产数据
export function addAssetData(data) {
  return request({
    url: '/agriculture/assetData',
    method: 'post',
    data: data
  })
}

// 修改资产数据
export function updateAssetData(data) {
  return request({
    url: '/agriculture/assetData',
    method: 'put',
    data: data
  })
}

// 删除资产数据
export function delAssetData(assetId) {
  return request({
    url: '/agriculture/assetData/' + assetId,
    method: 'delete'
  })
}
