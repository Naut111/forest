package com.frog.agriculture.service;

import java.util.List;
import com.frog.agriculture.domain.ForestAfforestationPlan;

public interface IForestAfforestationPlanService 
{
    public ForestAfforestationPlan selectForestAfforestationPlanById(Long planId);
    public ForestAfforestationPlan selectForestAfforestationPlanByLandId(Long landId);
    public List<ForestAfforestationPlan> selectForestAfforestationPlanList(ForestAfforestationPlan forestAfforestationPlan);
    public int insertForestAfforestationPlan(ForestAfforestationPlan forestAfforestationPlan);
    public int updateForestAfforestationPlan(ForestAfforestationPlan forestAfforestationPlan);
    public int deleteForestAfforestationPlanByIds(Long[] planIds);
    public int deleteForestAfforestationPlanById(Long planId);
}