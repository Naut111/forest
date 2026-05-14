package com.frog.forestry.service.impl;

import java.util.List;
import com.frog.common.utils.DateUtils;
import com.frog.common.utils.SecurityUtils;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;
import com.frog.forestry.mapper.ForestryMaterialMapper;
import com.frog.forestry.domain.ForestryMaterial;
import com.frog.forestry.service.IForestryMaterialService;
import com.frog.common.annotation.TenantScope;

/**
 * 林业物资Service业务层处理
 *
 * @author frog
 * @date 2026-04-14
 */
@Service
public class ForestryMaterialServiceImpl implements IForestryMaterialService
{
    @Autowired
    private ForestryMaterialMapper forestryMaterialMapper;

    @Override
    public ForestryMaterial selectForestryMaterialByMaterialId(Long materialId)
    {
        return forestryMaterialMapper.selectForestryMaterialByMaterialId(materialId);
    }

    @TenantScope
    @Override
    public List<ForestryMaterial> selectForestryMaterialList(ForestryMaterial forestryMaterial)
    {
        return forestryMaterialMapper.selectForestryMaterialList(forestryMaterial);
    }

    @Override
    public int insertForestryMaterial(ForestryMaterial forestryMaterial)
    {
        forestryMaterial.setCreateBy(SecurityUtils.getUserId().toString());
        forestryMaterial.setCreateTime(DateUtils.getNowDate());
        return forestryMaterialMapper.insertForestryMaterial(forestryMaterial);
    }

    @Override
    public int updateForestryMaterial(ForestryMaterial forestryMaterial)
    {
        forestryMaterial.setUpdateBy(SecurityUtils.getUserId().toString());
        forestryMaterial.setUpdateTime(DateUtils.getNowDate());
        return forestryMaterialMapper.updateForestryMaterial(forestryMaterial);
    }

    @Override
    public int deleteForestryMaterialByMaterialIds(Long[] materialIds)
    {
        return forestryMaterialMapper.deleteForestryMaterialByMaterialIds(materialIds);
    }

    @Override
    public int deleteForestryMaterialByMaterialId(Long materialId)
    {
        return forestryMaterialMapper.deleteForestryMaterialByMaterialId(materialId);
    }
}
