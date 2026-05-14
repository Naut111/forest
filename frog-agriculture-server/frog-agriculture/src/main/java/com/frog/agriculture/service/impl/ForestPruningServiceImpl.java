package com.frog.agriculture.service.impl;

import java.util.List;
import com.frog.common.utils.DateUtils;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;
import com.frog.agriculture.mapper.ForestPruningMapper;
import com.frog.agriculture.domain.ForestPruning;
import com.frog.agriculture.service.IForestPruningService;

@Service
public class ForestPruningServiceImpl implements IForestPruningService 
{
    @Autowired
    private ForestPruningMapper forestPruningMapper;

    @Override
    public ForestPruning selectForestPruningById(Long pruningId)
    {
        return forestPruningMapper.selectForestPruningById(pruningId);
    }

    @Override
    public ForestPruning selectForestPruningByLandId(Long landId)
    {
        return forestPruningMapper.selectForestPruningByLandId(landId);
    }

    @Override
    public List<ForestPruning> selectForestPruningList(ForestPruning forestPruning)
    {
        return forestPruningMapper.selectForestPruningList(forestPruning);
    }

    @Override
    public int insertForestPruning(ForestPruning forestPruning)
    {
        forestPruning.setCreateTime(DateUtils.getNowDate());
        return forestPruningMapper.insertForestPruning(forestPruning);
    }

    @Override
    public int updateForestPruning(ForestPruning forestPruning)
    {
        forestPruning.setUpdateTime(DateUtils.getNowDate());
        return forestPruningMapper.updateForestPruning(forestPruning);
    }

    @Override
    public int deleteForestPruningByIds(Long[] pruningIds)
    {
        return forestPruningMapper.deleteForestPruningByIds(pruningIds);
    }

    @Override
    public int deleteForestPruningById(Long pruningId)
    {
        return forestPruningMapper.deleteForestPruningById(pruningId);
    }
}