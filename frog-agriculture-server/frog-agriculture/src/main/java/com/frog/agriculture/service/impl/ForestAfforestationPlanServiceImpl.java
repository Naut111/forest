package com.frog.agriculture.service.impl;

import java.util.List;
import com.frog.common.utils.DateUtils;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;
import com.frog.agriculture.mapper.ForestAfforestationPlanMapper;
import com.frog.agriculture.domain.ForestAfforestationPlan;
import com.frog.agriculture.service.IForestAfforestationPlanService;

@Service
public class ForestAfforestationPlanServiceImpl implements IForestAfforestationPlanService 
{
    @Autowired
    private ForestAfforestationPlanMapper forestAfforestationPlanMapper;

    @Override
    public ForestAfforestationPlan selectForestAfforestationPlanById(Long planId)
    {
        return forestAfforestationPlanMapper.selectForestAfforestationPlanById(planId);
    }

    @Override
    public ForestAfforestationPlan selectForestAfforestationPlanByLandId(Long landId)
    {
        return forestAfforestationPlanMapper.selectForestAfforestationPlanByLandId(landId);
    }

    @Override
    public List<ForestAfforestationPlan> selectForestAfforestationPlanList(ForestAfforestationPlan forestAfforestationPlan)
    {
        return forestAfforestationPlanMapper.selectForestAfforestationPlanList(forestAfforestationPlan);
    }

    @Override
    public int insertForestAfforestationPlan(ForestAfforestationPlan forestAfforestationPlan)
    {
        forestAfforestationPlan.setCreateTime(DateUtils.getNowDate());
        return forestAfforestationPlanMapper.insertForestAfforestationPlan(forestAfforestationPlan);
    }

    @Override
    public int updateForestAfforestationPlan(ForestAfforestationPlan forestAfforestationPlan)
    {
        forestAfforestationPlan.setUpdateTime(DateUtils.getNowDate());
        return forestAfforestationPlanMapper.updateForestAfforestationPlan(forestAfforestationPlan);
    }

    @Override
    public int deleteForestAfforestationPlanByIds(Long[] planIds)
    {
        return forestAfforestationPlanMapper.deleteForestAfforestationPlanByIds(planIds);
    }

    @Override
    public int deleteForestAfforestationPlanById(Long planId)
    {
        return forestAfforestationPlanMapper.deleteForestAfforestationPlanById(planId);
    }
}