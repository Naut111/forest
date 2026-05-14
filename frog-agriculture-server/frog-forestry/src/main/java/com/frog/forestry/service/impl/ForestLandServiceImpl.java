package com.frog.forestry.service.impl;

import java.util.List;
import com.frog.common.utils.DateUtils;
import com.frog.common.utils.SecurityUtils;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;
import com.frog.forestry.mapper.ForestLandMapper;
import com.frog.forestry.domain.ForestLand;
import com.frog.forestry.service.IForestLandService;
import com.frog.common.annotation.TenantScope;

/**
 * 林地Service业务层处理
 *
 * @author frog
 * @date 2026-04-14
 */
@Service
public class ForestLandServiceImpl implements IForestLandService
{
    @Autowired
    private ForestLandMapper forestLandMapper;

    @Override
    public ForestLand selectForestLandByLandId(Long landId)
    {
        return forestLandMapper.selectForestLandByLandId(landId);
    }

    @TenantScope
    @Override
    public List<ForestLand> selectForestLandList(ForestLand forestLand)
    {
        return forestLandMapper.selectForestLandList(forestLand);
    }

    @Override
    public int insertForestLand(ForestLand forestLand)
    {
        forestLand.setCreateBy(SecurityUtils.getUserId().toString());
        forestLand.setCreateTime(DateUtils.getNowDate());
        return forestLandMapper.insertForestLand(forestLand);
    }

    @Override
    public int updateForestLand(ForestLand forestLand)
    {
        forestLand.setUpdateBy(SecurityUtils.getUserId().toString());
        forestLand.setUpdateTime(DateUtils.getNowDate());
        return forestLandMapper.updateForestLand(forestLand);
    }

    @Override
    public int deleteForestLandByLandIds(Long[] landIds)
    {
        return forestLandMapper.deleteForestLandByLandIds(landIds);
    }

    @Override
    public int deleteForestLandByLandId(Long landId)
    {
        return forestLandMapper.deleteForestLandByLandId(landId);
    }
}
