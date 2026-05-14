package com.frog.agriculture.mapper;

import java.util.List;
import com.frog.agriculture.domain.ForestPruning;

public interface ForestPruningMapper 
{
    public ForestPruning selectForestPruningById(Long pruningId);
    public ForestPruning selectForestPruningByLandId(Long landId);
    public List<ForestPruning> selectForestPruningList(ForestPruning forestPruning);
    public int insertForestPruning(ForestPruning forestPruning);
    public int updateForestPruning(ForestPruning forestPruning);
    public int deleteForestPruningById(Long pruningId);
    public int deleteForestPruningByIds(Long[] pruningIds);
}