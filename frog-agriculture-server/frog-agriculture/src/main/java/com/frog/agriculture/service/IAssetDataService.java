package com.frog.agriculture.service;

import java.util.List;
import com.frog.agriculture.domain.AssetData;

/**
 * 资产数据 Service 接口
 */
public interface IAssetDataService 
{
    /**
     * 查询资产数据
     */
    public AssetData selectAssetDataById(Long assetId);

    /**
     * 查询资产数据列表
     */
    public List<AssetData> selectAssetDataList(AssetData assetData);

    /**
     * 新增资产数据
     */
    public int insertAssetData(AssetData assetData);

    /**
     * 修改资产数据
     */
    public int updateAssetData(AssetData assetData);

    /**
     * 批量删除资产数据
     */
    public int deleteAssetDataByIds(Long[] assetIds);

    /**
     * 删除资产数据信息
     */
    public int deleteAssetDataById(Long assetId);
}
