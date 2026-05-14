package com.frog.forestry.mapper;

import java.util.List;
import com.frog.forestry.domain.ForestryMaterial;

/**
 * 林业物资Mapper接口
 *
 * @author frog
 * @date 2026-04-14
 */
public interface ForestryMaterialMapper
{
    public ForestryMaterial selectForestryMaterialByMaterialId(Long materialId);

    public List<ForestryMaterial> selectForestryMaterialList(ForestryMaterial forestryMaterial);

    public int insertForestryMaterial(ForestryMaterial forestryMaterial);

    public int updateForestryMaterial(ForestryMaterial forestryMaterial);

    public int deleteForestryMaterialByMaterialId(Long materialId);

    public int deleteForestryMaterialByMaterialIds(Long[] materialIds);
}
