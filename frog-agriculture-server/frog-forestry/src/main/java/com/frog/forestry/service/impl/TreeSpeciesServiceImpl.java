package com.frog.forestry.service.impl;

import java.util.List;
import com.frog.common.utils.DateUtils;
import com.frog.common.utils.SecurityUtils;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;
import com.frog.forestry.mapper.TreeSpeciesMapper;
import com.frog.forestry.domain.TreeSpecies;
import com.frog.forestry.service.ITreeSpeciesService;
import com.frog.common.annotation.TenantScope;

/**
 * 树种Service业务层处理
 *
 * @author frog
 * @date 2026-04-14
 */
@Service
public class TreeSpeciesServiceImpl implements ITreeSpeciesService
{
    @Autowired
    private TreeSpeciesMapper treeSpeciesMapper;

    @Override
    public TreeSpecies selectTreeSpeciesBySpeciesId(Long speciesId)
    {
        return treeSpeciesMapper.selectTreeSpeciesBySpeciesId(speciesId);
    }

    @TenantScope
    @Override
    public List<TreeSpecies> selectTreeSpeciesList(TreeSpecies treeSpecies)
    {
        return treeSpeciesMapper.selectTreeSpeciesList(treeSpecies);
    }

    @Override
    public int insertTreeSpecies(TreeSpecies treeSpecies)
    {
        treeSpecies.setCreateBy(SecurityUtils.getUserId().toString());
        treeSpecies.setCreateTime(DateUtils.getNowDate());
        return treeSpeciesMapper.insertTreeSpecies(treeSpecies);
    }

    @Override
    public int updateTreeSpecies(TreeSpecies treeSpecies)
    {
        treeSpecies.setUpdateBy(SecurityUtils.getUserId().toString());
        treeSpecies.setUpdateTime(DateUtils.getNowDate());
        return treeSpeciesMapper.updateTreeSpecies(treeSpecies);
    }

    @Override
    public int deleteTreeSpeciesBySpeciesIds(Long[] speciesIds)
    {
        return treeSpeciesMapper.deleteTreeSpeciesBySpeciesIds(speciesIds);
    }

    @Override
    public int deleteTreeSpeciesBySpeciesId(Long speciesId)
    {
        return treeSpeciesMapper.deleteTreeSpeciesBySpeciesId(speciesId);
    }
}
