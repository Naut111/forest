package com.frog.agriculture.service.impl;

import java.util.List;
import com.frog.common.utils.DateUtils;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;
import com.frog.agriculture.mapper.ForestSurvivalCheckMapper;
import com.frog.agriculture.domain.ForestSurvivalCheck;
import com.frog.agriculture.service.IForestSurvivalCheckService;

@Service
public class ForestSurvivalCheckServiceImpl implements IForestSurvivalCheckService 
{
    @Autowired
    private ForestSurvivalCheckMapper forestSurvivalCheckMapper;

    @Override
    public ForestSurvivalCheck selectForestSurvivalCheckById(Long checkId)
    {
        return forestSurvivalCheckMapper.selectForestSurvivalCheckById(checkId);
    }

    @Override
    public ForestSurvivalCheck selectForestSurvivalCheckByLandId(Long landId)
    {
        return forestSurvivalCheckMapper.selectForestSurvivalCheckByLandId(landId);
    }

    @Override
    public List<ForestSurvivalCheck> selectForestSurvivalCheckList(ForestSurvivalCheck forestSurvivalCheck)
    {
        return forestSurvivalCheckMapper.selectForestSurvivalCheckList(forestSurvivalCheck);
    }

    @Override
    public int insertForestSurvivalCheck(ForestSurvivalCheck forestSurvivalCheck)
    {
        forestSurvivalCheck.setCreateTime(DateUtils.getNowDate());
        return forestSurvivalCheckMapper.insertForestSurvivalCheck(forestSurvivalCheck);
    }

    @Override
    public int updateForestSurvivalCheck(ForestSurvivalCheck forestSurvivalCheck)
    {
        forestSurvivalCheck.setUpdateTime(DateUtils.getNowDate());
        return forestSurvivalCheckMapper.updateForestSurvivalCheck(forestSurvivalCheck);
    }

    @Override
    public int deleteForestSurvivalCheckByIds(Long[] checkIds)
    {
        return forestSurvivalCheckMapper.deleteForestSurvivalCheckByIds(checkIds);
    }

    @Override
    public int deleteForestSurvivalCheckById(Long checkId)
    {
        return forestSurvivalCheckMapper.deleteForestSurvivalCheckById(checkId);
    }
}