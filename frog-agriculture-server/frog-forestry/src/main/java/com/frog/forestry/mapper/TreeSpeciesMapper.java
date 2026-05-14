package com.frog.forestry.mapper;

import java.util.List;
import com.frog.forestry.domain.TreeSpecies;

/**
 * 树种Mapper接口
 *
 * @author frog
 * @date 2026-04-14
 */
public interface TreeSpeciesMapper
{
    public TreeSpecies selectTreeSpeciesBySpeciesId(Long speciesId);

    public List<TreeSpecies> selectTreeSpeciesList(TreeSpecies treeSpecies);

    public int insertTreeSpecies(TreeSpecies treeSpecies);

    public int updateTreeSpecies(TreeSpecies treeSpecies);

    public int deleteTreeSpeciesBySpeciesId(Long speciesId);

    public int deleteTreeSpeciesBySpeciesIds(Long[] speciesIds);
}
