package com.frog.livestock.service.impl;

import java.util.List;
import com.frog.common.utils.DateUtils;
import com.frog.common.utils.SecurityUtils;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;
import com.frog.livestock.mapper.LivestockFacilityMapper;
import com.frog.livestock.domain.LivestockFacility;
import com.frog.livestock.service.ILivestockFacilityService;
import com.frog.common.annotation.TenantScope;

/**
 * 养殖设施Service业务层处理
 *
 * @author frog
 * @date 2026-04-14
 */
@Service
public class LivestockFacilityServiceImpl implements ILivestockFacilityService
{
    @Autowired
    private LivestockFacilityMapper livestockFacilityMapper;

    @Override
    public LivestockFacility selectLivestockFacilityByFacilityId(Long facilityId)
    {
        return livestockFacilityMapper.selectLivestockFacilityByFacilityId(facilityId);
    }

    @TenantScope
    @Override
    public List<LivestockFacility> selectLivestockFacilityList(LivestockFacility livestockFacility)
    {
        return livestockFacilityMapper.selectLivestockFacilityList(livestockFacility);
    }

    @Override
    public int insertLivestockFacility(LivestockFacility livestockFacility)
    {
        livestockFacility.setCreateBy(SecurityUtils.getUserId().toString());
        livestockFacility.setCreateTime(DateUtils.getNowDate());
        return livestockFacilityMapper.insertLivestockFacility(livestockFacility);
    }

    @Override
    public int updateLivestockFacility(LivestockFacility livestockFacility)
    {
        livestockFacility.setUpdateBy(SecurityUtils.getUserId().toString());
        livestockFacility.setUpdateTime(DateUtils.getNowDate());
        return livestockFacilityMapper.updateLivestockFacility(livestockFacility);
    }

    @Override
    public int deleteLivestockFacilityByFacilityIds(Long[] facilityIds)
    {
        return livestockFacilityMapper.deleteLivestockFacilityByFacilityIds(facilityIds);
    }

    @Override
    public int deleteLivestockFacilityByFacilityId(Long facilityId)
    {
        return livestockFacilityMapper.deleteLivestockFacilityByFacilityId(facilityId);
    }
}
