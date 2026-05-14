package com.frog.agriculture.service;

import java.util.List;
import com.frog.agriculture.domain.ForestSurvivalCheck;

public interface IForestSurvivalCheckService 
{
    public ForestSurvivalCheck selectForestSurvivalCheckById(Long checkId);
    public ForestSurvivalCheck selectForestSurvivalCheckByLandId(Long landId);
    public List<ForestSurvivalCheck> selectForestSurvivalCheckList(ForestSurvivalCheck forestSurvivalCheck);
    public int insertForestSurvivalCheck(ForestSurvivalCheck forestSurvivalCheck);
    public int updateForestSurvivalCheck(ForestSurvivalCheck forestSurvivalCheck);
    public int deleteForestSurvivalCheckByIds(Long[] checkIds);
    public int deleteForestSurvivalCheckById(Long checkId);
}