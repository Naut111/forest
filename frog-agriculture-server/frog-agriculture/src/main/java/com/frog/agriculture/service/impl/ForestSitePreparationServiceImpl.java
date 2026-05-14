package com.frog.agriculture.service.impl;

import java.util.List;
import com.frog.common.utils.DateUtils;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;
import com.frog.agriculture.mapper.ForestSitePreparationMapper;
import com.frog.agriculture.domain.ForestSitePreparation;
import com.frog.agriculture.service.IForestSitePreparationService;

@Service
public class ForestSitePreparationServiceImpl implements IForestSitePreparationService 
{
    @Autowired
    private ForestSitePreparationMapper forestSitePreparationMapper;

    @Override
    public ForestSitePreparation selectForestSitePreparationById(Long preparationId)
    {
        return forestSitePreparationMapper.selectForestSitePreparationById(preparationId);
    }

    @Override
    public ForestSitePreparation selectForestSitePreparationByLandId(Long landId)
    {
        return forestSitePreparationMapper.selectForestSitePreparationByLandId(landId);
    }

    @Override
    public List<ForestSitePreparation> selectForestSitePreparationList(ForestSitePreparation forestSitePreparation)
    {
        return forestSitePreparationMapper.selectForestSitePreparationList(forestSitePreparation);
    }

    @Override
    public int insertForestSitePreparation(ForestSitePreparation forestSitePreparation)
    {
        forestSitePreparation.setCreateTime(DateUtils.getNowDate());
        return forestSitePreparationMapper.insertForestSitePreparation(forestSitePreparation);
    }

    @Override
    public int updateForestSitePreparation(ForestSitePreparation forestSitePreparation)
    {
        forestSitePreparation.setUpdateTime(DateUtils.getNowDate());
        return forestSitePreparationMapper.updateForestSitePreparation(forestSitePreparation);
    }

    @Override
    public int deleteForestSitePreparationByIds(Long[] preparationIds)
    {
        return forestSitePreparationMapper.deleteForestSitePreparationByIds(preparationIds);
    }

    @Override
    public int deleteForestSitePreparationById(Long preparationId)
    {
        return forestSitePreparationMapper.deleteForestSitePreparationById(preparationId);
    }
}