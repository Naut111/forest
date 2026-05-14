package com.frog.agriculture.mapper;

import java.util.List;
import com.frog.agriculture.domain.AssetProject;
import com.frog.agriculture.domain.AssetData;

/**
 * 资产数据 Mapper 接口
 */
public interface AssetDataMapper 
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
     * 删除资产数据
     */
    public int deleteAssetDataById(Long assetId);

    /**
     * 批量删除资产数据
     */
    public int deleteAssetDataByIds(Long[] assetIds);
}
