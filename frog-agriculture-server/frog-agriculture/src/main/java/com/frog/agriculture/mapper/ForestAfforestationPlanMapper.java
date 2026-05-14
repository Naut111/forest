package com.frog.agriculture.mapper;

import java.util.List;
import com.frog.agriculture.domain.ForestAfforestationPlan;

public interface ForestAfforestationPlanMapper 
{
    public ForestAfforestationPlan selectForestAfforestationPlanById(Long planId);
    public ForestAfforestationPlan selectForestAfforestationPlanByLandId(Long landId);
    public List<ForestAfforestationPlan> selectForestAfforestationPlanList(ForestAfforestationPlan forestAfforestationPlan);
    public int insertForestAfforestationPlan(ForestAfforestationPlan forestAfforestationPlan);
    public int updateForestAfforestationPlan(ForestAfforestationPlan forestAfforestationPlan);
    public int deleteForestAfforestationPlanById(Long planId);
    public int deleteForestAfforestationPlanByIds(Long[] planIds);
}