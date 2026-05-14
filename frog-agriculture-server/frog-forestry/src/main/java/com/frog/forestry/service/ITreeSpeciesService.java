package com.frog.forestry.service;

import java.util.List;
import com.frog.forestry.domain.TreeSpecies;

/**
 * 树种Service接口
 *
 * @author frog
 * @date 2026-04-14
 */
public interface ITreeSpeciesService
{
    public TreeSpecies selectTreeSpeciesBySpeciesId(Long speciesId);

    public List<TreeSpecies> selectTreeSpeciesList(TreeSpecies treeSpecies);

    public int insertTreeSpecies(TreeSpecies treeSpecies);

    public int updateTreeSpecies(TreeSpecies treeSpecies);

    public int deleteTreeSpeciesBySpeciesIds(Long[] speciesIds);

    public int deleteTreeSpeciesBySpeciesId(Long speciesId);
}
