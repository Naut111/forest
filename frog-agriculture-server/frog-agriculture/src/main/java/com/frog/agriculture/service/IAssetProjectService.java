package com.frog.agriculture.service;

import java.util.List;
import com.frog.agriculture.domain.AssetProject;

/**
 * 资产项目 Service 接口
 */
public interface IAssetProjectService 
{
    /**
     * 查询资产项目
     */
    public AssetProject selectAssetProjectById(Long projectId);

    /**
     * 查询资产项目列表
     */
    public List<AssetProject> selectAssetProjectList(AssetProject assetProject);

    /**
     * 新增资产项目
     */
    public int insertAssetProject(AssetProject assetProject);

    /**
     * 修改资产项目
     */
    public int updateAssetProject(AssetProject assetProject);

    /**
     * 批量删除资产项目
     */
    public int deleteAssetProjectByIds(Long[] projectIds);

    /**
     * 删除资产项目信息
     */
    public int deleteAssetProjectById(Long projectId);
}
