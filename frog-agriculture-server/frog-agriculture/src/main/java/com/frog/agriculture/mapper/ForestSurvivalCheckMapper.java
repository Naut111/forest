package com.frog.agriculture.mapper;

import java.util.List;
import com.frog.agriculture.domain.ForestSurvivalCheck;

public interface ForestSurvivalCheckMapper 
{
    public ForestSurvivalCheck selectForestSurvivalCheckById(Long checkId);
    public ForestSurvivalCheck selectForestSurvivalCheckByLandId(Long landId);
    public List<ForestSurvivalCheck> selectForestSurvivalCheckList(ForestSurvivalCheck forestSurvivalCheck);
    public int insertForestSurvivalCheck(ForestSurvivalCheck forestSurvivalCheck);
    public int updateForestSurvivalCheck(ForestSurvivalCheck forestSurvivalCheck);
    public int deleteForestSurvivalCheckById(Long checkId);
    public int deleteForestSurvivalCheckByIds(Long[] checkIds);
}