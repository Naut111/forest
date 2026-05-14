package com.frog.agriculture.service;

import java.util.List;
import com.frog.agriculture.domain.ForestPruning;

public interface IForestPruningService 
{
    public ForestPruning selectForestPruningById(Long pruningId);
    public ForestPruning selectForestPruningByLandId(Long landId);
    public List<ForestPruning> selectForestPruningList(ForestPruning forestPruning);
    public int insertForestPruning(ForestPruning forestPruning);
    public int updateForestPruning(ForestPruning forestPruning);
    public int deleteForestPruningByIds(Long[] pruningIds);
    public int deleteForestPruningById(Long pruningId);
}